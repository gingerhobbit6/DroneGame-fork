"""Optional outbound SAPIENT v2 test stream from a signed-in game browser.

This is a replay/output interface. It does not apply peer tasks to the game.
The browser must project messages and assert real map geodesy before sending.
"""

import asyncio
import json
import math
import secrets
import time
from datetime import datetime, timezone
from dataclasses import dataclass
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.db.account_stores import SqliteAccountStore
from app.db.connection import connect
from app.routes.auth import COOKIE
from app.sapient_v2.client import RegistrationRejected, SapientClient
from app.sapient_v2.codec import InvalidSapientMessage, from_json
from app.services.accounts import AccountService
from sapient_msg.bsi_flex_335_v2_0.registration_pb2 import Registration
from sapient_msg.bsi_flex_335_v2_0.sapient_message_pb2 import SapientMessage
from sapient_msg.bsi_flex_335_v2_0.status_report_pb2 import StatusReport

router = APIRouter(prefix="/api/v1")
MAX_WS_BYTES = 1024 * 1024
MAX_NODES = 32
AUTH_CHECK_INTERVAL = 5.0
SEND_WAIT_SECONDS = 1.0
OUTBOUND_TYPES = {"registration", "status_report", "detection_report", "alert"}
INTERVAL_SCALE = {1: 1e-9, 2: 1e-6, 3: 1e-3, 4: 1, 5: 60, 6: 3600, 7: 86400}
ULID_ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"


def same_origin(websocket: WebSocket) -> bool:
    """WebSockets bypass the JSON request guard, so check Origin explicitly."""
    host = websocket.headers.get("host")
    origin = websocket.headers.get("origin")
    scheme = "https" if websocket.url.scheme == "wss" else "http"
    return bool(host and origin and origin == f"{scheme}://{host}")


def safe_status_interval(message: Any) -> bool:
    duration = message.registration.status_definition.status_interval
    seconds = duration.value * INTERVAL_SCALE.get(duration.units, 0)
    return math.isfinite(seconds) and 1 <= seconds <= 3600


def replay_message(raw: dict[str, Any]) -> SapientMessage:
    """Create a bridge-owned protobuf with the capabilities of an output-only replay."""
    message = from_json(raw)
    content = message.WhichOneof("content")
    if content == "registration":
        note = "Simulated replay. This node accepts no external commands or region tasks."
        message.additional_information = "\n".join(filter(None, (note, message.additional_information)))
        for mode in message.registration.mode_definition:
            mode.ClearField("mode_parameter")
            task = mode.task
            task.concurrent_tasks = 0
            task.ClearField("command")
            # v2 requires the original region type and area formats even with zero tasks.
            region = task.region_definition
            region.ClearField("class_filter_definition")
            region.ClearField("behaviour_filter_definition")
            region.ClearField("settle_time")
    elif content == "status_report":
        message.status_report.ClearField("active_task_id")
    elif content == "detection_report":
        message.detection_report.ClearField("task_id")
    return message


def fresh_ulid() -> str:
    """Create a bridge lifecycle ID, separate from the game's deterministic IDs."""
    value = ((time.time_ns() // 1_000_000) << 80) | int.from_bytes(secrets.token_bytes(10), "big")
    return "".join(ULID_ALPHABET[(value >> (5 * shift)) & 31] for shift in range(25, -1, -1))


@dataclass
class NodeStream:
    registration: Any
    status: Any | None = None
    goodbye: Any | None = None
    client: SapientClient | None = None
    task: asyncio.Task[None] | None = None
    failed: bool = False


class OutboundBridge:
    """One browser session, with a separate TCP session for each edge node."""

    def __init__(self, websocket: WebSocket, host: str, port: int) -> None:
        self.websocket = websocket
        self.host, self.port = host, port
        self.nodes: dict[str, NodeStream] = {}
        self.send_lock = asyncio.Lock()
        self.closed = False

    async def notice(self, kind: str, **fields: str) -> None:
        if self.closed:
            return
        async with self.send_lock:
            try:
                await self.websocket.send_json({"kind": kind, **fields})
            except RuntimeError:
                self.closed = True

    async def _peer_message(self, node_id: str, message: Any) -> None:
        content = message.WhichOneof("content")
        await self.notice("peer", type=content, node_id=node_id)
        if content == "task":
            # This output-only bridge cannot honestly acknowledge or execute a task.
            node = self.nodes.get(node_id.lower())
            if node and node.client:
                node.failed = True
                await node.client.stop()

    async def _run_client(self, node_id: str, client: SapientClient) -> None:
        try:
            await client.run()
        except RegistrationRejected:
            node = self.nodes.get(node_id.lower())
            if node:
                node.failed = True
            await self.notice("error", code="REGISTRATION_REJECTED", detail="The peer rejected this node", node_id=node_id)
        except Exception:
            node = self.nodes.get(node_id.lower())
            if node:
                node.failed = True
            await self.notice("error", code="PEER_SESSION_FAILED", detail="The peer session stopped", node_id=node_id)

    @staticmethod
    def _goodbye(node: NodeStream) -> Any:
        if node.goodbye is not None:
            return node.goodbye
        # Closing this optional bridge is a current lifecycle event. Earlier
        # simulation observations retain their original simulated timestamps.
        message = type(node.status)()
        message.CopyFrom(node.status)
        message.timestamp.FromDatetime(datetime.now(timezone.utc))
        message.status_report.report_id = fresh_ulid()
        message.status_report.system = StatusReport.SYSTEM_GOODBYE
        message.status_report.info = StatusReport.INFO_NEW
        return message

    async def handle(self, data: Any) -> None:
        if not isinstance(data, dict) or data.get("source") != "real-map-pack" or not isinstance(data.get("message"), dict):
            await self.notice("error", code="INVALID_STREAM_FRAME", detail="Expected projected message from a real map pack")
            return
        raw = data["message"]
        types = OUTBOUND_TYPES.intersection(raw)
        if len(types) != 1 or len(set(raw).intersection({"registration_ack", "task", "task_ack", "alert_ack", "error"})):
            await self.notice("error", code="UNSUPPORTED_CONTENT", detail="This stream accepts edge-node output only")
            return
        content = next(iter(types))
        try:
            message = replay_message(raw)
        except (InvalidSapientMessage, ValueError, TypeError, RecursionError):
            await self.notice("error", code="INVALID_PROTOBUF", detail="The projected message failed v2 field validation")
            return
        if message.WhichOneof("content") != content:
            await self.notice("error", code="UNSUPPORTED_CONTENT", detail="Decoded content differs from the stream type")
            return
        node_id = message.node_id
        node_key = node_id.lower()
        if content == "registration":
            if node_key in self.nodes:
                await self.notice("error", code="ALREADY_REGISTERED", detail="This node already has a stream", node_id=node_id)
                return
            if len(self.nodes) >= MAX_NODES:
                await self.notice("error", code="NODE_LIMIT", detail="The stream has reached its node limit")
                return
            if any(n.node_type == Registration.NODE_TYPE_FUSION_NODE for n in message.registration.node_definition):
                await self.notice("error", code="FUSION_UNSUPPORTED", detail="Fusion-node output needs a separate live-mode interface")
                return
            if not safe_status_interval(message):
                await self.notice("error", code="UNSAFE_STATUS_INTERVAL", detail="Status interval must be between 1 and 3600 seconds")
                return
            self.nodes[node_key] = NodeStream(registration=message)
        else:
            node = self.nodes.get(node_key)
            if node is None:
                await self.notice("error", code="REGISTRATION_REQUIRED", detail="Register the node before its reports", node_id=node_id)
                return
            if node.failed:
                await self.notice("error", code="PEER_SESSION_FAILED", detail="The peer session has stopped", node_id=node_id)
                return
            if node.client is None:
                if content != "status_report":
                    await self.notice("error", code="INITIAL_STATUS_REQUIRED", detail="Send initial status before other reports", node_id=node_id)
                    return
                node.status = message
                try:
                    client = SapientClient(
                        self.host, self.port,
                        registration_factory=lambda node=node: node.registration,
                        status_factory=lambda node=node: node.status,
                        on_message=lambda packet, node_id=node_id: self._peer_message(node_id, packet),
                        goodbye_factory=lambda node=node: self._goodbye(node),
                        queue_size=256,
                    )
                except (ValueError, InvalidSapientMessage):
                    await self.notice("error", code="INVALID_REGISTRATION", detail="This node cannot start a peer session", node_id=node_id)
                    return
                node.client = client
                node.task = asyncio.create_task(self._run_client(node_id, client))
            else:
                if content == "status_report" and message.status_report.system == StatusReport.SYSTEM_GOODBYE:
                    node.goodbye = message
                    node.failed = True
                    await node.client.stop()
                    if node.task:
                        try:
                            await asyncio.wait_for(node.task, timeout=3)
                        except asyncio.TimeoutError:
                            node.task.cancel()
                            await asyncio.gather(node.task, return_exceptions=True)
                    self.nodes.pop(node_key, None)
                    await self.notice("accepted", type=content, node_id=node_id)
                    return
                if content == "status_report":
                    node.status = message
                try:
                    await asyncio.wait_for(node.client.send(message), timeout=SEND_WAIT_SECONDS)
                except (asyncio.TimeoutError, RuntimeError, InvalidSapientMessage):
                    node.failed = True
                    await node.client.stop()
                    await self.notice("error", code="PEER_BACKPRESSURE", detail="The node's outbound queue is unavailable", node_id=node_id)
                    return
        await self.notice("accepted", type=content, node_id=node_id)

    async def close(self) -> None:
        self.closed = True
        for node in self.nodes.values():
            if node.client:
                await node.client.stop()
        tasks = [node.task for node in self.nodes.values() if node.task]
        if tasks:
            done, pending = await asyncio.wait(tasks, timeout=3)
            for task in pending:
                task.cancel()
            await asyncio.gather(*pending, return_exceptions=True)
            await asyncio.gather(*done, return_exceptions=True)


@router.websocket("/sapient-v2/stream")
async def stream(websocket: WebSocket) -> None:
    endpoint = websocket.app.state.sapient_v2_endpoint
    if endpoint is None or not same_origin(websocket):
        await websocket.close(code=1008)
        return
    conn = connect(websocket.app.state.db_path)
    try:
        accounts = AccountService(SqliteAccountStore(conn))
        token = websocket.cookies.get(COOKIE)
        if accounts.user_for(token) is None:
            await websocket.close(code=1008)
            return
        slots = websocket.app.state.sapient_v2_slots
        try:
            await asyncio.wait_for(slots.acquire(), timeout=0.1)
        except asyncio.TimeoutError:
            await websocket.close(code=1013)
            return
        try:
            await websocket.accept()
            bridge = OutboundBridge(websocket, *endpoint)
            await bridge.notice("ready")
            try:
                while True:
                    if accounts.user_for(token) is None:
                        await websocket.close(code=1008)
                        break
                    try:
                        raw = await asyncio.wait_for(websocket.receive_text(), timeout=AUTH_CHECK_INTERVAL)
                    except asyncio.TimeoutError:
                        continue
                    if accounts.user_for(token) is None:
                        await websocket.close(code=1008)
                        break
                    if len(raw.encode("utf-8")) > MAX_WS_BYTES:
                        await websocket.close(code=1009)
                        break
                    try:
                        data = json.loads(raw)
                    except (ValueError, RecursionError):
                        await bridge.notice("error", code="INVALID_JSON", detail="Expected a JSON object")
                        continue
                    await bridge.handle(data)
            except WebSocketDisconnect:
                pass
            finally:
                await bridge.close()
        finally:
            slots.release()
    finally:
        conn.close()

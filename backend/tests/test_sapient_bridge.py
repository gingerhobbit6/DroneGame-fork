"""The optional browser stream is gated and never accepts peer tasking as game input."""

import asyncio
import json
from contextlib import ExitStack, contextmanager

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from app.main import create_app, sapient_v2_endpoint
from app.routes import sapient_bridge
from conftest import sign_up
from sapient_msg.bsi_flex_335_v2_0.sapient_message_pb2 import SapientMessage

ORIGIN = {"origin": "http://localhost"}
URL = "/api/v1/sapient-v2/stream"
NODE = "11111111-1111-4111-8111-111111111111"


def ws_headers(client, origin=ORIGIN):
    cookie = client.cookies.get("sg_session")
    return {"host": "localhost", **origin, **({"cookie": f"sg_session={cookie}"} if cookie else {})}


@contextmanager
def connected(tmp_path, monkeypatch, *, enabled=True, signed_in=True, port=12345):
    if enabled:
        monkeypatch.setenv("SAPIENT_V2_HOST", "127.0.0.1")
        monkeypatch.setenv("SAPIENT_V2_PORT", str(port))
    else:
        monkeypatch.delenv("SAPIENT_V2_HOST", raising=False)
        monkeypatch.delenv("SAPIENT_V2_PORT", raising=False)
    with TestClient(create_app(tmp_path / "test.db", game=tmp_path / "no-game"), base_url="http://localhost") as client:
        if signed_in:
            assert sign_up(client).status_code == 201
        yield client


@pytest.mark.parametrize("enabled,signed_in,origin", [
    (False, True, ORIGIN),
    (True, False, ORIGIN),
    (True, True, {}),
    (True, True, {"origin": "http://attacker.example"}),
    (True, True, {"origin": "http://localhost:8200"}),
])
def test_handshake_refuses_disabled_unauthorised_and_cross_origin(tmp_path, monkeypatch, enabled, signed_in, origin):
    with connected(tmp_path, monkeypatch, enabled=enabled, signed_in=signed_in) as client:
        with pytest.raises(WebSocketDisconnect) as error:
            with client.websocket_connect(URL, headers=ws_headers(client, origin)):
                pass
        assert error.value.code == 1008


def test_config_requires_complete_operator_endpoint(monkeypatch):
    monkeypatch.delenv("SAPIENT_V2_HOST", raising=False)
    monkeypatch.delenv("SAPIENT_V2_PORT", raising=False)
    assert sapient_v2_endpoint() is None
    monkeypatch.setenv("SAPIENT_V2_HOST", "example.invalid")
    with pytest.raises(ValueError):
        sapient_v2_endpoint()
    monkeypatch.setenv("SAPIENT_V2_PORT", "0")
    with pytest.raises(ValueError):
        sapient_v2_endpoint()
    monkeypatch.setenv("SAPIENT_V2_PORT", "1234")
    assert sapient_v2_endpoint() == ("example.invalid", 1234)


class FakeClient:
    instances = []

    def __init__(self, host, port, registration_factory, status_factory, on_message, **kwargs):
        self.host, self.port = host, port
        self.registration_factory, self.status_factory = registration_factory, status_factory
        self.on_message = on_message
        self.sent = []
        self.stopped = asyncio.Event()
        self.instances.append(self)

    async def send(self, message):
        self.sent.append(message)

    async def run(self):
        await self.stopped.wait()

    async def stop(self):
        self.stopped.set()


def parsed(data):
    kind = next(k for k in ("registration", "status_report", "detection_report", "alert") if k in data)
    message = SapientMessage(node_id=data["node_id"])
    getattr(message, kind).SetInParent()
    if kind == "registration":
        message.registration.node_definition.add(node_type=data.get("node_type", 2))
        interval = message.registration.status_definition.status_interval
        interval.units = data[kind].get("interval_units", 4)
        interval.value = data[kind].get("interval_value", 5)
    elif kind == "status_report":
        message.status_report.system = data[kind].get("system", 1)
    return message


def frame(kind, *, node_id=NODE, **extra):
    return {"source": "real-map-pack", "message": {"node_id": node_id, kind: {}, **extra}}


def test_ready_sequence_forwarding_and_shutdown(tmp_path, monkeypatch, capsys):
    FakeClient.instances.clear()
    monkeypatch.setattr(sapient_bridge, "SapientClient", FakeClient)
    monkeypatch.setattr(sapient_bridge, "from_json", parsed)
    with connected(tmp_path, monkeypatch) as client:
        with client.websocket_connect(URL, headers=ws_headers(client)) as ws:
            assert ws.receive_json() == {"kind": "ready"}
            ws.send_json(frame("detection_report"))
            assert ws.receive_json()["code"] == "REGISTRATION_REQUIRED"
            ws.send_json(frame("registration"))
            assert ws.receive_json()["type"] == "registration"
            ws.send_json(frame("detection_report"))
            assert ws.receive_json()["code"] == "INITIAL_STATUS_REQUIRED"
            ws.send_json(frame("status_report"))
            assert ws.receive_json()["type"] == "status_report"
            ws.send_json(frame("detection_report"))
            assert ws.receive_json()["type"] == "detection_report"
            assert len(FakeClient.instances) == 1
            fake = FakeClient.instances[0]
            assert (fake.host, fake.port) == ("127.0.0.1", 12345)
            assert fake.registration_factory().WhichOneof("content") == "registration"
            assert fake.status_factory().WhichOneof("content") == "status_report"
            assert len(fake.sent) == 1
        assert fake.stopped.is_set()
        output = capsys.readouterr()
        assert client.cookies.get("sg_session") not in output.out + output.err


def test_invalid_frame_is_reported_and_oversized_frame_closes(tmp_path, monkeypatch):
    with connected(tmp_path, monkeypatch) as client:
        with client.websocket_connect(URL, headers=ws_headers(client)) as ws:
            assert ws.receive_json() == {"kind": "ready"}
            ws.send_text("{")
            assert ws.receive_json()["code"] == "INVALID_JSON"
            ws.send_text("[" * 10000 + "0" + "]" * 10000)
            assert ws.receive_json()["code"] == "INVALID_JSON"
            ws.send_json({"message": {"node_id": NODE, "registration": {}}})
            assert ws.receive_json()["code"] == "INVALID_STREAM_FRAME"
            ws.send_text(json.dumps({"junk": "x" * sapient_bridge.MAX_WS_BYTES}))
            with pytest.raises(WebSocketDisconnect) as error:
                ws.receive_json()
            assert error.value.code == 1009


def test_fusion_and_task_messages_are_not_forwarded(tmp_path, monkeypatch):
    FakeClient.instances.clear()
    monkeypatch.setattr(sapient_bridge, "SapientClient", FakeClient)
    monkeypatch.setattr(sapient_bridge, "from_json", parsed)
    with connected(tmp_path, monkeypatch) as client:
        with client.websocket_connect(URL, headers=ws_headers(client)) as ws:
            ws.receive_json()
            ws.send_json(frame("registration", node_type=20))
            assert ws.receive_json()["code"] == "FUSION_UNSUPPORTED"
            ws.send_json({"source": "real-map-pack", "message": {"node_id": NODE, "task": {}}})
            assert ws.receive_json()["code"] == "UNSUPPORTED_CONTENT"
            assert not FakeClient.instances


def test_stream_requires_the_decoded_content_to_match_the_declared_type(tmp_path, monkeypatch):
    packet = SapientMessage(node_id=NODE)
    packet.status_report.SetInParent()
    monkeypatch.setattr(sapient_bridge, "from_json", lambda _: packet)
    with connected(tmp_path, monkeypatch) as client:
        with client.websocket_connect(URL, headers=ws_headers(client)) as ws:
            assert ws.receive_json()["kind"] == "ready"
            ws.send_json(frame("registration"))
            assert ws.receive_json()["code"] == "UNSUPPORTED_CONTENT"


def test_rejects_unsafe_status_interval(tmp_path, monkeypatch):
    monkeypatch.setattr(sapient_bridge, "from_json", parsed)
    with connected(tmp_path, monkeypatch) as client:
        with client.websocket_connect(URL, headers=ws_headers(client)) as ws:
            ws.receive_json()
            ws.send_json({"source": "real-map-pack", "message": {
                "node_id": NODE, "registration": {"interval_units": 1, "interval_value": 1},
            }})
            assert ws.receive_json()["code"] == "UNSAFE_STATUS_INTERVAL"


def test_idle_session_revocation_closes_stream(tmp_path, monkeypatch):
    monkeypatch.setattr(sapient_bridge, "AUTH_CHECK_INTERVAL", 0.05)
    with connected(tmp_path, monkeypatch) as client:
        with client.websocket_connect(URL, headers=ws_headers(client)) as ws:
            assert ws.receive_json() == {"kind": "ready"}
            assert client.post("/api/v1/auth/sign-out", json={}).status_code == 204
            with pytest.raises(WebSocketDisconnect) as error:
                ws.receive_json()
            assert error.value.code == 1008


def test_server_wide_stream_limit(tmp_path, monkeypatch):
    with connected(tmp_path, monkeypatch) as client:
        headers = ws_headers(client)
        with ExitStack() as stack:
            for _ in range(4):
                ws = stack.enter_context(client.websocket_connect(URL, headers=headers.copy()))
                assert ws.receive_json() == {"kind": "ready"}
            with pytest.raises(WebSocketDisconnect) as error:
                with client.websocket_connect(URL, headers=headers.copy()):
                    pass
            assert error.value.code == 1013


def test_game_goodbye_stops_node_once(tmp_path, monkeypatch):
    FakeClient.instances.clear()
    monkeypatch.setattr(sapient_bridge, "SapientClient", FakeClient)
    monkeypatch.setattr(sapient_bridge, "from_json", parsed)
    with connected(tmp_path, monkeypatch) as client:
        with client.websocket_connect(URL, headers=ws_headers(client)) as ws:
            ws.receive_json()
            for kind in ("registration", "status_report"):
                ws.send_json(frame(kind))
                assert ws.receive_json()["kind"] == "accepted"
            ws.send_json({"source": "real-map-pack", "message": {
                "node_id": NODE, "status_report": {"system": 5},
            }})
            assert ws.receive_json()["kind"] == "accepted"
            assert FakeClient.instances[0].stopped.is_set()
            assert FakeClient.instances[0].sent == []
            ws.send_json(frame("detection_report"))
            assert ws.receive_json()["code"] == "REGISTRATION_REQUIRED"


def test_backpressure_refuses_report_without_stalling_websocket(tmp_path, monkeypatch):
    class StalledClient(FakeClient):
        async def send(self, message):
            await asyncio.Event().wait()

    StalledClient.instances.clear()
    monkeypatch.setattr(sapient_bridge, "SapientClient", StalledClient)
    monkeypatch.setattr(sapient_bridge, "from_json", parsed)
    monkeypatch.setattr(sapient_bridge, "SEND_WAIT_SECONDS", 0.02)
    with connected(tmp_path, monkeypatch) as client:
        with client.websocket_connect(URL, headers=ws_headers(client)) as ws:
            ws.receive_json()
            for kind in ("registration", "status_report"):
                ws.send_json(frame(kind))
                assert ws.receive_json()["kind"] == "accepted"
            ws.send_json(frame("detection_report"))
            assert ws.receive_json()["code"] == "PEER_BACKPRESSURE"
            assert StalledClient.instances[0].stopped.is_set()
            ws.send_json(frame("detection_report"))
            assert ws.receive_json()["code"] == "PEER_SESSION_FAILED"

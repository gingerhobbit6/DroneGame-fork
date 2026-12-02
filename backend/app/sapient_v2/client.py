"""One optional SAPIENT node's bounded TCP connection lifecycle."""

import asyncio
import contextlib
import math
import time
from collections.abc import Awaitable, Callable

from sapient_msg.bsi_flex_335_v2_0.sapient_message_pb2 import SapientMessage

from .codec import InvalidSapientMessage, read_frame, validate_message, write_frame

MessageFactory = Callable[[], SapientMessage]
MessageHandler = Callable[[SapientMessage], Awaitable[None]]


class RegistrationRejected(RuntimeError):
    """The peer refused a node's registration."""


class SapientClient:
    """Run a single logical node's v2.0 session without affecting game state.

    The caller supplies registration/status messages and handles inbound tasks
    or alerts. An optional heartbeat factory must supply a fresh timestamp and
    report ID on each call. This class owns framing and connection lifecycle.
    """

    def __init__(
        self,
        host: str,
        port: int,
        registration_factory: MessageFactory,
        status_factory: MessageFactory,
        on_message: MessageHandler,
        *,
        goodbye_factory: MessageFactory | None = None,
        heartbeat_factory: MessageFactory | None = None,
        retry_delay: float = 10.0,
        reregister_after: float = 120.0,
        registration_timeout: float = 30.0,
        queue_size: int = 256,
        connect: Callable[[str, int], Awaitable[tuple[asyncio.StreamReader, asyncio.StreamWriter]]] = asyncio.open_connection,
        monotonic: Callable[[], float] = time.monotonic,
    ) -> None:
        if not host or not (1 <= port <= 65535):
            raise ValueError("a TCP host and port are required")
        if retry_delay < 0 or reregister_after <= 0 or registration_timeout <= 0 or queue_size < 1:
            raise ValueError("invalid session timing or queue size")
        self.host, self.port = host, port
        self.registration_factory = registration_factory
        self.status_factory = status_factory
        self.goodbye_factory = goodbye_factory
        self.heartbeat_factory = heartbeat_factory
        self.on_message = on_message
        self.retry_delay = retry_delay
        self.reregister_after = reregister_after
        self.registration_timeout = registration_timeout
        self._connect = connect
        self._monotonic = monotonic
        self._outgoing: asyncio.Queue[SapientMessage] = asyncio.Queue(maxsize=queue_size)
        self._inflight: SapientMessage | None = None
        self._stop = asyncio.Event()
        self._writer: asyncio.StreamWriter | None = None
        self._write_lock = asyncio.Lock()
        self._registered = False
        self._lost_at: float | None = None
        self._running = False
        initial = self.registration_factory()
        validate_message(initial)
        if initial.WhichOneof("content") != "registration":
            raise ValueError("registration_factory must produce Registration")
        self.node_id = initial.node_id
        interval = initial.registration.status_definition.status_interval
        scale = {1: 1e-9, 2: 1e-6, 3: 1e-3, 4: 1, 5: 60, 6: 3600, 7: 86400}
        if interval.units not in scale:
            raise ValueError("registration status_interval has unsupported units")
        self.status_interval = interval.value * scale[interval.units]
        if not math.isfinite(self.status_interval) or self.status_interval < 1:
            raise ValueError("registration status_interval must be at least one second")

    def _matches_node(self, node_id: str) -> bool:
        return node_id.lower() == self.node_id.lower()

    async def send(self, message: SapientMessage) -> None:
        """Queue an outbound message, applying backpressure at the stated limit."""
        validate_message(message)
        if not self._matches_node(message.node_id):
            raise InvalidSapientMessage("message node_id differs from this TCP session")
        if self._stop.is_set():
            raise RuntimeError("SAPIENT client has stopped")
        await self._outgoing.put(message)

    async def stop(self) -> None:
        """Request shutdown; the run loop sends GOODBYE when connected."""
        self._stop.set()

    def _fresh(self, factory: MessageFactory, content: str) -> SapientMessage:
        message = factory()
        validate_message(message)
        if not self._matches_node(message.node_id) or message.WhichOneof("content") != content:
            raise InvalidSapientMessage(f"factory must produce {content} for {self.node_id}")
        return message

    async def _register(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        await write_frame(writer, self._fresh(self.registration_factory, "registration"))
        answer = await asyncio.wait_for(read_frame(reader), timeout=self.registration_timeout)
        if answer.WhichOneof("content") == "error":
            raise RegistrationRejected("peer returned Error for registration")
        if answer.WhichOneof("content") != "registration_ack":
            raise InvalidSapientMessage("expected RegistrationAck before initial status")
        if answer.destination_id and not self._matches_node(answer.destination_id):
            raise InvalidSapientMessage("RegistrationAck names a different node")
        if not answer.registration_ack.acceptance:
            raise RegistrationRejected("peer rejected registration: " + "; ".join(answer.registration_ack.ack_response_reason))
        self._registered = True

    async def _receive(self, reader: asyncio.StreamReader) -> None:
        while not self._stop.is_set():
            await self.on_message(await read_frame(reader))

    async def _transmit(self, writer: asyncio.StreamWriter) -> None:
        while not self._stop.is_set():
            if self._inflight is None:
                self._inflight = await self._outgoing.get()
            async with self._write_lock:
                await write_frame(writer, self._inflight)
            self._inflight = None

    async def _periodic_status(self, writer: asyncio.StreamWriter) -> None:
        assert self.heartbeat_factory is not None
        while not self._stop.is_set():
            await asyncio.sleep(self.status_interval)
            if self._stop.is_set():
                break
            async with self._write_lock:
                await write_frame(writer, self._fresh(self.heartbeat_factory, "status_report"))

    async def _exchange(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        tasks = {
            asyncio.create_task(self._receive(reader)),
            asyncio.create_task(self._transmit(writer)),
            asyncio.create_task(self._stop.wait()),
        }
        if self.heartbeat_factory is not None:
            tasks.add(asyncio.create_task(self._periodic_status(writer)))
        done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        for task in pending:
            task.cancel()
        for task in pending:
            with contextlib.suppress(asyncio.CancelledError):
                await task
        for task in done:
            await task

    async def _retry_wait(self) -> None:
        with contextlib.suppress(asyncio.TimeoutError):
            await asyncio.wait_for(self._stop.wait(), timeout=self.retry_delay)

    async def run(self) -> None:
        """Connect, register and exchange messages until stopped; retry lost TCP."""
        if self._running:
            raise RuntimeError("SAPIENT client is already running")
        self._running = True
        try:
            while not self._stop.is_set():
                writer = None
                active = False
                try:
                    reader, writer = await self._connect(self.host, self.port)
                    self._writer = writer
                    if not self._registered or (
                        self._lost_at is not None and self._monotonic() - self._lost_at >= self.reregister_after
                    ):
                        await self._register(reader, writer)
                    await write_frame(writer, self._fresh(self.status_factory, "status_report"))
                    active = True
                    self._lost_at = None
                    await self._exchange(reader, writer)
                except RegistrationRejected:
                    raise
                except (OSError, EOFError, asyncio.IncompleteReadError, asyncio.TimeoutError, InvalidSapientMessage):
                    if self._lost_at is None:
                        self._lost_at = self._monotonic()
                finally:
                    if writer is not None:
                        if self._stop.is_set() and active and self.goodbye_factory is not None:
                            with contextlib.suppress(OSError, InvalidSapientMessage):
                                async with self._write_lock:
                                    await write_frame(writer, self._fresh(self.goodbye_factory, "status_report"))
                        writer.close()
                        with contextlib.suppress(OSError, asyncio.TimeoutError):
                            await asyncio.wait_for(writer.wait_closed(), timeout=2)
                    self._writer = None
                if not self._stop.is_set():
                    await self._retry_wait()
        finally:
            self._running = False

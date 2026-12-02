"""Wire-level behaviour against local fake SAPIENT v2.0 TCP peers."""

import asyncio

import pytest

from app.sapient_v2.client import RegistrationRejected, SapientClient
from app.sapient_v2.codec import InvalidSapientMessage, from_json, read_frame, validate_message, write_frame

NODE_ID = "3518b9ad-12b2-483c-9684-487455a4eff5"
PEER_ID = "f30d0a31-8082-49bc-b05b-37816458539b"
ULID = "01ARZ3NDEKTSV4RRFFQ69G5FAV"
STAMP = "2026-11-24T12:00:00Z"


def registration():
    return from_json(
        {
            "timestamp": STAMP,
            "node_id": NODE_ID,
            "registration": {
                "node_definition": [{"node_type": "NODE_TYPE_RADAR"}],
                "icd_version": "BSI Flex 335 v2.0",
                "capabilities": [{"category": "Radar", "type": "Detection"}],
                "status_definition": {"status_interval": {"units": "TIME_UNITS_SECONDS", "value": 5}},
                "mode_definition": [
                    {
                        "mode_name": "Detect",
                        "mode_type": "MODE_TYPE_DEFAULT",
                        "settle_time": {"units": "TIME_UNITS_SECONDS", "value": 0},
                        "task": {
                            "region_definition": {
                                "region_type": ["REGION_TYPE_AREA_OF_INTEREST"],
                                "region_area": [
                                    {
                                        "location_units": "LOCATION_COORDINATE_SYSTEM_LAT_LNG_DEG_M",
                                        "location_datum": "LOCATION_DATUM_WGS84_E",
                                    }
                                ],
                            }
                        },
                    }
                ],
                "config_data": [{"manufacturer": "Test", "model": "Radar"}],
            },
        }
    )


def status(system="SYSTEM_OK"):
    return from_json(
        {
            "timestamp": STAMP,
            "node_id": NODE_ID,
            "status_report": {
                "report_id": ULID,
                "system": system,
                "info": "INFO_NEW",
                "mode": "Detect",
            },
        }
    )


def ack(acceptance=True):
    return from_json(
        {
            "timestamp": STAMP,
            "node_id": PEER_ID,
            "destination_id": NODE_ID,
            "registration_ack": {"acceptance": acceptance},
        }
    )


def error():
    return from_json(
        {
            "timestamp": STAMP,
            "node_id": PEER_ID,
            "destination_id": NODE_ID,
            "error": {"packet": "AA==", "error_message": ["Invalid message"]},
        }
    )


def task():
    return from_json(
        {
            "timestamp": STAMP,
            "node_id": PEER_ID,
            "destination_id": NODE_ID,
            "task": {"task_id": ULID, "control": "CONTROL_START", "command": {"request": "Detect"}},
        }
    )


def test_client_handshake_task_delivery_and_goodbye():
    async def scenario():
        observed = []

        async def peer(reader, writer):
            observed.append((await read_frame(reader)).WhichOneof("content"))
            await write_frame(writer, ack())
            observed.append((await read_frame(reader)).WhichOneof("content"))
            await write_frame(writer, error())
            await write_frame(writer, task())
            observed.append((await read_frame(reader)).status_report.system)
            writer.close()
            await writer.wait_closed()

        server = await asyncio.start_server(peer, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        received = []
        client = None

        async def on_message(message):
            received.append(message)
            if message.WhichOneof("content") == "task":
                await client.stop()

        client = SapientClient("127.0.0.1", port, registration, status, on_message, goodbye_factory=lambda: status("SYSTEM_GOODBYE"))
        try:
            await asyncio.wait_for(client.run(), timeout=2)
            await asyncio.sleep(0)
        finally:
            server.close()
            await server.wait_closed()
        assert observed == ["registration", "status_report", 5]
        assert received == [error(), task()]
    asyncio.run(scenario())


@pytest.mark.parametrize("answer", [ack(False), error()])
def test_rejected_registration_does_not_send_status(answer):
    async def scenario():
        observed = []

        async def peer(reader, writer):
            observed.append((await read_frame(reader)).WhichOneof("content"))
            await write_frame(writer, answer)
            observed.append(await asyncio.wait_for(reader.read(1), timeout=1))
            writer.close()
            await writer.wait_closed()

        server = await asyncio.start_server(peer, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        async def on_message(_message):
            pytest.fail("message callback must not run before registration")

        client = SapientClient("127.0.0.1", port, registration, status, on_message)
        try:
            with pytest.raises(RegistrationRejected):
                await asyncio.wait_for(client.run(), timeout=2)
            await asyncio.sleep(0)
        finally:
            server.close()
            await server.wait_closed()
        assert observed == ["registration", b""]
    asyncio.run(scenario())


def test_periodic_status_uses_registered_interval():
    async def scenario():
        observed = []
        client = None

        def quick_registration():
            message = registration()
            message.registration.status_definition.status_interval.value = 1
            return message

        def fresh_heartbeat():
            message = status()
            message.timestamp.FromJsonString("2026-11-24T12:00:01Z")
            message.status_report.report_id = "01ARZ3NDEKTSV4RRFFQ69G5FAW"
            message.status_report.info = 2  # INFO_UNCHANGED
            return message

        async def peer(reader, writer):
            assert (await read_frame(reader)).WhichOneof("content") == "registration"
            await write_frame(writer, ack())
            observed.append((await read_frame(reader)).WhichOneof("content"))
            observed.append((await read_frame(reader)).WhichOneof("content"))
            await write_frame(writer, task())
            writer.close()
            await writer.wait_closed()

        async def on_message(_message):
            await client.stop()

        server = await asyncio.start_server(peer, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        client = SapientClient("127.0.0.1", port, quick_registration, status, on_message, heartbeat_factory=fresh_heartbeat)
        try:
            await asyncio.wait_for(client.run(), timeout=2)
        finally:
            server.close()
            await server.wait_closed()
        assert observed == ["status_report", "status_report"]
    asyncio.run(scenario())


@pytest.mark.parametrize("units,value", [(1, 5), (4, float("nan")), (99, 5)])
def test_unsafe_heartbeat_interval_is_rejected(units, value):
    def unsafe_registration():
        message = registration()
        message.registration.status_definition.status_interval.units = units
        message.registration.status_definition.status_interval.value = value
        return message

    async def on_message(_message):
        pytest.fail("message callback must not run")

    with pytest.raises(ValueError, match="status_interval"):
        SapientClient("127.0.0.1", 1, unsafe_registration, status, on_message)


def test_outgoing_queue_applies_backpressure_then_delivers():
    async def scenario():
        observed = []
        client = None

        async def peer(reader, writer):
            assert (await read_frame(reader)).WhichOneof("content") == "registration"
            await write_frame(writer, ack())
            for _ in range(3):
                observed.append((await read_frame(reader)).WhichOneof("content"))
            await write_frame(writer, task())
            writer.close()
            await writer.wait_closed()

        async def on_message(_message):
            await client.stop()

        server = await asyncio.start_server(peer, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        client = SapientClient("127.0.0.1", port, registration, status, on_message, queue_size=1)
        await client.send(status())
        blocked_send = asyncio.create_task(client.send(status()))
        await asyncio.sleep(0)
        assert not blocked_send.done()
        try:
            await asyncio.wait_for(client.run(), timeout=2)
            await asyncio.wait_for(blocked_send, timeout=1)
        finally:
            server.close()
            await server.wait_closed()
        assert observed == ["status_report"] * 3
    asyncio.run(scenario())


def test_client_rejects_wrong_node_and_stopped_sends():
    async def scenario():
        async def on_message(_message):
            pytest.fail("no peer is connected")

        client = SapientClient("127.0.0.1", 1, registration, status, on_message)
        wrong_node = task()
        with pytest.raises(InvalidSapientMessage, match="node_id"):
            await client.send(wrong_node)
        await client.stop()
        with pytest.raises(RuntimeError, match="stopped"):
            await client.send(status())
    asyncio.run(scenario())


def test_required_region_type_cannot_be_unspecified():
    message = registration()
    message.registration.mode_definition[0].task.region_definition.region_type[0] = 0
    with pytest.raises(InvalidSapientMessage, match="UNSPECIFIED"):
        validate_message(message)


def test_client_retries_failed_connect_before_registering():
    async def scenario():
        attempts = 0
        client = None

        async def connect(host, port):
            nonlocal attempts
            attempts += 1
            if attempts == 1:
                raise ConnectionRefusedError("local test outage")
            return await asyncio.open_connection(host, port)

        async def peer(reader, writer):
            assert (await read_frame(reader)).WhichOneof("content") == "registration"
            await write_frame(writer, ack())
            assert (await read_frame(reader)).WhichOneof("content") == "status_report"
            await write_frame(writer, task())
            writer.close()
            await writer.wait_closed()

        async def on_message(_message):
            await client.stop()

        server = await asyncio.start_server(peer, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        client = SapientClient("127.0.0.1", port, registration, status, on_message, retry_delay=0.01, connect=connect)
        try:
            await asyncio.wait_for(client.run(), timeout=2)
        finally:
            server.close()
            await server.wait_closed()
        assert attempts == 2
    asyncio.run(scenario())


@pytest.mark.parametrize("outage_seconds, expected_second", [(0, "status_report"), (121, "registration")])
def test_client_reconnect_and_reregistration(outage_seconds, expected_second):
    async def scenario():
        observed = []
        clock = [0.0]
        attempts = 0
        client = None

        async def peer(reader, writer):
            connection = len(observed)
            first = await read_frame(reader)
            observed.append(first.WhichOneof("content"))
            if connection == 0 or expected_second == "registration":
                await write_frame(writer, ack())
                assert (await read_frame(reader)).WhichOneof("content") == "status_report"
            if connection:
                await write_frame(writer, task())
            writer.close()
            await writer.wait_closed()

        async def connect(host, port):
            nonlocal attempts
            attempts += 1
            if attempts == 2:
                clock[0] += outage_seconds
            return await asyncio.open_connection(host, port)

        async def on_message(message):
            assert message == task()
            await client.stop()

        server = await asyncio.start_server(peer, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        client = SapientClient("127.0.0.1", port, registration, status, on_message, retry_delay=0.01, connect=connect, monotonic=lambda: clock[0])
        try:
            await asyncio.wait_for(client.run(), timeout=2)
        finally:
            server.close()
            await server.wait_closed()
        assert observed == ["registration", expected_second]
    asyncio.run(scenario())

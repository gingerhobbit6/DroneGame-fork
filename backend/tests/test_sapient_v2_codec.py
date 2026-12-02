"""Official SAPIENT v2.0 protobuf conversion and binary framing boundaries."""

import asyncio
import struct

import pytest

from app.sapient_v2.codec import InvalidSapientMessage, from_json, read_frame, to_json, validate_message, write_frame
from test_sapient_v2_protocol import PEER_ID, registration

NODE_ID = "3518b9ad-12b2-483c-9684-487455a4eff5"
ULID = "01ARZ3NDEKTSV4RRFFQ69G5FAV"
STAMP = "2026-11-24T12:00:00Z"


def task():
    return from_json(
        {
            "timestamp": STAMP,
            "node_id": NODE_ID,
            "task": {"task_id": ULID, "control": "CONTROL_START", "command": {"request": "Detect"}},
        }
    )


def test_official_proto_json_round_trip_and_required_fields():
    message = task()
    assert from_json(to_json(message)) == message
    assert message.DESCRIPTOR.full_name == "sapient_msg.bsi_flex_335_v2_0.SapientMessage"
    with pytest.raises(InvalidSapientMessage, match="node_id"):
        from_json({"timestamp": STAMP, "node_id": "invalid", "task": {"task_id": ULID}})
    with pytest.raises(InvalidSapientMessage, match="ULID"):
        from_json({"timestamp": STAMP, "node_id": NODE_ID, "task": {"task_id": "Z" * 26, "control": "CONTROL_START"}})
    with pytest.raises(InvalidSapientMessage, match="UNSPECIFIED"):
        from_json({"timestamp": STAMP, "node_id": NODE_ID, "task": {"task_id": ULID, "control": "CONTROL_UNSPECIFIED"}})
    with pytest.raises(InvalidSapientMessage, match="unknown"):
        from_json({"timestamp": STAMP, "node_id": NODE_ID, "unknown": True})
    with pytest.raises(InvalidSapientMessage, match="control"):
        from_json({"timestamp": STAMP, "node_id": NODE_ID, "task": {"task_id": ULID}})
    with pytest.raises(InvalidSapientMessage, match="content"):
        from_json({"timestamp": STAMP, "node_id": NODE_ID})
    with pytest.raises(InvalidSapientMessage, match="object"):
        from_json([])
    with pytest.raises(TypeError, match="official"):
        validate_message({})


def test_bounded_little_endian_frame_and_truncation():
    async def scenario():
        payload = task().SerializeToString()
        reader = asyncio.StreamReader()
        reader.feed_data(struct.pack("<I", len(payload)) + payload)
        reader.feed_eof()
        assert await read_frame(reader) == task()

        for length, fragment, expected in [(1025, b"", InvalidSapientMessage), (0, b"", InvalidSapientMessage), (len(payload), payload[:-1], asyncio.IncompleteReadError), (1, b"\xff", InvalidSapientMessage)]:
            bad = asyncio.StreamReader()
            bad.feed_data(struct.pack("<I", length) + fragment)
            bad.feed_eof()
            with pytest.raises(expected):
                await read_frame(bad, max_size=1024)

    asyncio.run(scenario())


def test_outbound_frame_size_is_bounded():
    class Writer:
        def write(self, _data):
            pytest.fail("oversized frame must not be written")

        async def drain(self):
            pytest.fail("oversized frame must not be drained")

    async def scenario():
        with pytest.raises(InvalidSapientMessage, match="frame length"):
            await write_frame(Writer(), task(), max_size=1)

    asyncio.run(scenario())


def status_data(**fields):
    return {
        "timestamp": STAMP,
        "node_id": NODE_ID,
        "status_report": {
            "report_id": ULID,
            "system": "SYSTEM_OK",
            "info": "INFO_NEW",
            "mode": "Default",
            **fields,
        },
    }


@pytest.mark.parametrize(("field", "identifier"), [
    ("node_id", "3518b9ad-12b2-183c-9684-487455a4eff5"),
    ("destination_id", "3518b9ad-12b2-483c-7684-487455a4eff5"),
])
def test_node_identifiers_require_uuid_v4(field, identifier):
    with pytest.raises(InvalidSapientMessage, match=rf"{field} must be a UUID v4"):
        from_json({**status_data(), field: identifier})


def test_identifier_case_round_trips_without_changing_spelling():
    report_id = ULID.lower()
    data = {**status_data(report_id=report_id), "node_id": NODE_ID.upper()}
    assert to_json(from_json(data)) == data


@pytest.mark.parametrize("suffix", ["I", "l", "O", "u", "\u212a"])
def test_ulid_rejects_non_alphabet_characters(suffix):
    with pytest.raises(InvalidSapientMessage, match="report_id must be a ULID"):
        from_json(status_data(report_id=ULID[:-1] + suffix))


@pytest.mark.parametrize(("fields", "path"), [
    ({"system": 4}, "system"),
    ({"power": {"source": 700}}, "power.source"),
    ({"status": [{"status_type": 1}, {"status_type": -1}]}, r"status\[1\].status_type"),
])
def test_numeric_enums_must_belong_to_the_pinned_schema(fields, path):
    with pytest.raises(InvalidSapientMessage, match=rf"status_report\.{path}.*enum"):
        from_json(status_data(**fields))


def test_optional_unspecified_enum_is_allowed():
    assert from_json(status_data(status=[{"status_type": 1, "status_level": 0}]))


@pytest.mark.parametrize(("seconds", "nanos"), [
    (-62_135_596_801, 0),
    (253_402_300_800, 0),
    (0, -1),
    (0, 1_000_000_000),
])
def test_binary_frames_reject_invalid_protobuf_timestamps(seconds, nanos):
    message = from_json(status_data())
    message.timestamp.seconds = seconds
    message.timestamp.nanos = nanos
    payload = message.SerializeToString()

    async def scenario():
        reader = asyncio.StreamReader()
        reader.feed_data(struct.pack("<I", len(payload)) + payload)
        reader.feed_eof()
        with pytest.raises(InvalidSapientMessage, match="SapientMessage.timestamp"):
            await read_frame(reader)

    asyncio.run(scenario())


@pytest.mark.parametrize("stamp", [
    "0001-01-01T00:00:00Z",
    "1970-01-01T00:00:00Z",
    "9999-12-31T23:59:59.999999999Z",
])
def test_valid_protobuf_timestamps_round_trip(stamp):
    data = {**status_data(), "timestamp": stamp}
    assert to_json(from_json(data)) == data


@pytest.mark.parametrize("acceptance", [True, False])
def test_registration_ack_requires_a_destination(acceptance):
    data = {"timestamp": STAMP, "node_id": NODE_ID, "registration_ack": {"acceptance": acceptance}}
    with pytest.raises(InvalidSapientMessage, match="destination_id is mandatory for registration_ack"):
        from_json(data)
    addressed = {**data, "destination_id": PEER_ID}
    assert to_json(from_json(addressed)) == addressed


def test_registration_validates_each_dependent_node_identifier():
    message = registration()
    message.registration.dependent_nodes.append(PEER_ID.upper())
    assert from_json(to_json(message)) == message

    message.registration.dependent_nodes.append("00000000-0000-0000-0000-000000000000")
    with pytest.raises(InvalidSapientMessage, match=r"registration\.dependent_nodes\[1\] must be a UUID v4"):
        validate_message(message)

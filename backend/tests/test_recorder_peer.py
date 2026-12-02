"""Controlled loopback checks. The responder is a test peer, independent of Dstl's services."""

import asyncio
import json
from contextlib import suppress

import pytest

from app.sapient_v2.codec import from_json, read_frame, write_frame
from tools import check_recorder_peer as probe

NODE = "63770a0c-ec78-4e41-8ffd-32a77f1f22f2"
PEER = "32bd9cbd-6d64-4a12-9161-5c775de1eec4"
START = "2026-01-01T00:00:00.000Z"
TIMES = [START, "2026-01-01T00:00:00.500Z", "2026-01-01T00:00:05.500Z", "2026-01-01T00:00:06Z"]


def fixture(path, change=None):
    rows = [{"timestamp": START, "node_id": NODE, "additional_information": probe.NOTE,
             "registration": probe.registration_body(500)}]
    for i, (_, value, info, system) in enumerate(probe.STATUSES):
        rows.append({"timestamp": TIMES[i], "node_id": NODE,
                     "status_report": probe.status_body(f"01KDVDNA00000000000000000{i}", value, info, system)})
    if change:
        change(rows)
    path.write_text("\n".join(json.dumps(row) for row in rows), encoding="utf-8")
    return path


def ack(*, accepted=True, destination=NODE):
    return from_json({"timestamp": START, "node_id": PEER, "destination_id": destination,
                      "registration_ack": {"acceptance": accepted}})


async def run_with_test_peer(path, replies):
    """Read complete frames until client close. Keep each connection's wire observations."""
    received = []
    tasks = []

    async def respond(reader, writer):
        index = len(received)
        frames = []
        received.append(frames)
        try:
            frames.append(await read_frame(reader))
            reply = replies[index]
            if reply == "malformed":
                writer.write(bytes(4))
                await writer.drain()
            elif reply != "silent":
                await write_frame(writer, reply)
            with suppress(asyncio.IncompleteReadError):
                while True:
                    frames.append(await read_frame(reader))
        finally:
            writer.close()
            await writer.wait_closed()

    def connect(reader, writer):
        tasks.append(asyncio.create_task(respond(reader, writer)))

    server = await asyncio.start_server(connect, probe.HOST, 0)
    async with server:
        result = await probe.exercise(path, server.sockets[0].getsockname()[1])
    await asyncio.wait_for(asyncio.gather(*tasks), 2)
    return result, received


def test_two_addressed_acceptances_then_distinct_reports_and_goodbye(tmp_path):
    path = fixture(tmp_path / "recorder.ndjson")
    result, frames = asyncio.run(run_with_test_peer(path, [ack(), ack(destination=NODE.upper())]))
    assert result["outcome"] == "exercise_completed"
    assert result["settleMilliseconds"] == 500
    assert [session["acceptedBy"] for session in result["sessions"]] == [PEER, PEER]
    assert [[w["status"] for w in session["writes"]] for session in result["sessions"]] == [
        ["waiting", "ready"], ["heartbeat", "goodbye"]]
    assert all([m.WhichOneof("content") for m in session] == ["registration", "status_report", "status_report"]
               for session in frames)
    expected, _ = probe.load_recorder(path)
    assert frames == [[expected[0], expected[1], expected[2]], [expected[0], expected[3], expected[4]]]
    assert "intentional disconnect" in result["sessions"][0]["close"]
    assert "Local TCP writes only" in result["statusEvidence"]


@pytest.mark.parametrize("reply,detail", [
    (ack(accepted=False), "rejected"),
    (ack(destination=PEER), "different node"),
    ("malformed", "frame length"),
    ("silent", "TimeoutError"),
])
def test_first_connection_failure_writes_no_status(tmp_path, monkeypatch, reply, detail):
    monkeypatch.setattr(probe, "IO_TIMEOUT", 0.3)
    result, frames = asyncio.run(run_with_test_peer(fixture(tmp_path / "recorder.ndjson"), [reply]))
    assert result["outcome"] == "failed"
    assert detail in result["error"]["detail"]
    assert "connection 1" in result["error"]["stage"]
    assert len(frames) == len(frames[0]) == 1
    assert result["sessions"][0]["writes"] == []


def test_rejection_after_reconnect_reports_only_first_session_progress(tmp_path):
    result, frames = asyncio.run(run_with_test_peer(fixture(tmp_path / "recorder.ndjson"),
                                                     [ack(), ack(accepted=False)]))
    assert result["outcome"] == "failed"
    assert "connection 2" in result["error"]["stage"]
    assert [len(session) for session in frames] == [3, 1]
    assert result["sessions"][1]["writes"] == []


@pytest.mark.parametrize("change", [
    lambda rows: rows[0].update(additional_information="arbitrary metadata"),
    lambda rows: rows[1].update(destination_id=PEER),
    lambda rows: rows[1]["status_report"].update(node_location={
        "coordinate_system": "LOCATION_COORDINATE_SYSTEM_LAT_LNG_DEG_M",
        "datum": "LOCATION_DATUM_WGS84_E", "x": 0, "y": 0, "z": 0,
    }),
    lambda rows: rows[0]["registration"]["config_data"][0].update(serial_number="unrequested"),
    lambda rows: rows[0]["registration"]["mode_definition"][0]["task"].update(concurrent_tasks=1),
    lambda rows: rows.pop(3),
])
def test_rejects_non_recorder_content_before_connect(tmp_path, monkeypatch, change):
    def forbidden(*args, **kwargs):
        pytest.fail("A non-recorder file reached the socket")

    monkeypatch.setattr(asyncio, "open_connection", forbidden)
    result = asyncio.run(probe.exercise(fixture(tmp_path / "recorder.ndjson", change), 9000))
    assert result["outcome"] == "failed"
    assert result["sessions"] == []
    assert result["error"]["stage"] == "validating recorder fixture"

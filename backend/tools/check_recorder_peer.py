"""Exercise the five-message recorder fixture against a test peer on IPv4 loopback.

In the isolated Windows test environment, run from backend after starting the Dstl peer:
    uv run --frozen python -m tools.check_recorder_peer recorder.ndjson --port 9000
"""

import argparse
import asyncio
import json
from contextlib import asynccontextmanager, suppress
from pathlib import Path

from app.routes.sapient_bridge import replay_message
from app.sapient_v2.codec import from_json, read_frame, to_json, write_frame
from tools.check_dstl_regressions import recorder_timing


HOST = "127.0.0.1"
IO_TIMEOUT = 30
MAX_FILE_BYTES = 16_384
MODE = "Recorder availability"
WAITING = "Waiting for first replay frame"
READY = "Replay frame available"
NOTE = "Offline replay of recorder availability. This software observer accepts no tasks or regions."
STATUSES = (
    ("waiting", WAITING, "INFO_NEW", "SYSTEM_OK"),
    ("ready", READY, "INFO_NEW", "SYSTEM_OK"),
    ("heartbeat", READY, "INFO_UNCHANGED", "SYSTEM_OK"),
    ("goodbye", READY, "INFO_NEW", "SYSTEM_GOODBYE"),
)


def registration_body(settle_ms):
    """Exact recorder declaration allowed in this isolated peer exercise."""
    return {
        "icd_version": "BSI Flex 335 v2.0",
        "name": "Simulation replay recorder",
        "node_definition": [{"node_type": "NODE_TYPE_OTHER", "node_sub_type": ["Software replay observer"]}],
        "capabilities": [{"category": "configuration", "type": "role", "value": "Recorder availability status"}],
        "config_data": [{"manufacturer": "Bombadil simulation", "model": "Replay recorder observer"}],
        "status_definition": {
            "status_interval": {"units": "TIME_UNITS_SECONDS", "value": 5},
            "status_report": [{"category": "STATUS_REPORT_CATEGORY_STATUS", "type": "Other",
                               "units": f"{WAITING}, {READY}", "on_change": True}],
        },
        "mode_definition": [{
            "mode_name": MODE,
            "mode_type": "MODE_TYPE_DEFAULT",
            "mode_description": "Reports whether the replay viewer can open a recorded frame.",
            "settle_time": {"units": "TIME_UNITS_MILLISECONDS", "value": settle_ms},
            "task": {
                "concurrent_tasks": 0,
                "region_definition": {
                    "region_type": ["REGION_TYPE_AREA_OF_INTEREST"],
                    "region_area": [{"location_units": "LOCATION_COORDINATE_SYSTEM_LAT_LNG_DEG_M",
                                     "location_datum": "LOCATION_DATUM_WGS84_E"}],
                },
            },
        }],
    }


def status_body(report_id, value, info, system):
    return {
        "report_id": report_id, "mode": MODE, "system": system, "info": info,
        "status": [{"status_type": "STATUS_TYPE_OTHER", "status_level": "STATUS_LEVEL_INFORMATION_STATUS",
                    "status_value": value}],
    }


def load_recorder(path):
    with path.open("rb") as source:
        data = source.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise ValueError("Recorder fixture exceeds its file limit")
    rows = [json.loads(line) for line in data.decode("utf-8-sig").splitlines() if line.strip()]
    if len(rows) != 5:
        raise ValueError("Expected the five-message recorder fixture")
    messages = [from_json(row) for row in rows]
    settle_ms = recorder_timing(messages)
    registration, *statuses = messages
    # Reconstruct the accepted fixture. Nothing from a supplied file can become arbitrary payload.
    def envelope(message):
        return {"node_id": registration.node_id, "timestamp": message.timestamp.ToJsonString()}

    safe = [{**envelope(registration), "additional_information": NOTE, "registration": registration_body(settle_ms)}]
    for message, (_, value, info, system) in zip(statuses, STATUSES, strict=True):
        body = status_body(message.status_report.report_id, value, info, system)
        safe.append({**envelope(message), "status_report": body})
    if [to_json(message) for message in messages] != safe:
        raise ValueError("Unexpected fields or values in recorder fixture")
    elapsed = (statuses[-1].timestamp.ToNanoseconds() - registration.timestamp.ToNanoseconds()) / 1e9
    if elapsed > 10:
        raise ValueError("Fixture exceeds the ten-second recorder exercise")
    return [replay_message(row) for row in safe], settle_ms


@asynccontextmanager
async def session(port):
    reader, writer = await asyncio.wait_for(asyncio.open_connection(HOST, port), IO_TIMEOUT)
    try:
        yield reader, writer
    finally:
        writer.close()
        with suppress(TimeoutError, OSError):
            await asyncio.wait_for(writer.wait_closed(), IO_TIMEOUT)


async def read_acceptance(reader, node_id):
    reply = await asyncio.wait_for(read_frame(reader, max_size=16_384), IO_TIMEOUT)
    if reply.WhichOneof("content") != "registration_ack":
        raise ValueError("Peer did not return RegistrationAck")
    if reply.destination_id.lower() != node_id.lower():
        raise ValueError("Peer acknowledgement addressed a different node")
    if not reply.registration_ack.acceptance:
        raise ValueError("Peer rejected the recorder registration")
    return reply.node_id


async def exercise(path, port):
    """Return observed acknowledgements and local TCP writes, including partial progress on failure."""
    report = {"endpoint": f"{HOST}:{port}", "outcome": "failed", "sessions": [],
              "statusEvidence": "Local TCP writes only. Verify receipt in the peer log."}
    stage = "validating recorder fixture"
    try:
        if not 1 <= port <= 65535:
            raise ValueError("Port must be in the range 1..65535")
        messages, report["settleMilliseconds"] = load_recorder(path)
        registration = messages[0]
        report["nodeId"] = registration.node_id
        clock = asyncio.get_running_loop()
        for number, positions in enumerate(((1, 2), (3, 4)), start=1):
            observed = {"connection": number, "registrationWritten": False, "writes": []}
            report["sessions"].append(observed)
            stage = f"opening loopback connection {number}"
            async with session(port) as (reader, writer):
                stage = f"writing registration on connection {number}"
                await asyncio.wait_for(write_frame(writer, registration), IO_TIMEOUT)
                observed["registrationWritten"] = True
                stage = f"awaiting addressed RegistrationAck on connection {number}"
                observed["acceptedBy"] = await read_acceptance(reader, registration.node_id)
                if number == 1:
                    began = clock.time()
                for i in positions:
                    message = messages[i]
                    label = STATUSES[i - 1][0]
                    stage = f"writing {label} on connection {number}"
                    offset = (message.timestamp.ToNanoseconds() - registration.timestamp.ToNanoseconds()) / 1e9
                    await asyncio.sleep(max(0, began + offset - clock.time()))
                    await asyncio.wait_for(write_frame(writer, message), IO_TIMEOUT)
                    observed["writes"].append({"status": label, "reportId": message.status_report.report_id,
                                               "timestamp": message.timestamp.ToJsonString()})
            observed["close"] = "intentional disconnect before goodbye" if number == 1 else "closed after goodbye"
        report["outcome"] = "exercise_completed"
    except (OSError, ValueError, EOFError, RecursionError) as error:
        report["error"] = {"stage": stage, "detail": str(error) or type(error).__name__}
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--port", type=int, required=True)
    args = parser.parse_args()
    result = asyncio.run(exercise(args.fixture, args.port))
    print(json.dumps(result, indent=2))
    raise SystemExit(result["outcome"] != "exercise_completed")

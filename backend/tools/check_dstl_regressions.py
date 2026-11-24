"""Compare Dstl's results for the one-wave export and its replay registrations.

From backend: uv run --frozen python -m tools.check_dstl_regressions capture.ndjson --recorder recorder.ndjson --harness CHECKOUT
The capture's adjacent .report.json manifest must come from capture-sapient-v2.mjs.
"""

import argparse
import json
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

from app.routes.sapient_bridge import replay_message
from app.sapient_v2.codec import from_json, to_json
from sapient_msg.bsi_flex_335_v2_0.registration_pb2 import Registration
from sapient_msg.bsi_flex_335_v2_0.status_report_pb2 import StatusReport
from tools.validate_dstl_capture import REVISION, build_validator, run_validator
from tools.validate_sapient_v2 import check_capture

TOOLS = Path(__file__).resolve().parent


def write_replay_registrations(capture, replay):
    """Project just those registrations eligible for the bridge, without opening a session."""
    registrations, edge_registrations = [], []
    with capture.open(encoding="utf-8-sig") as source, replay.open("w", encoding="utf-8") as output:
        for line in source:
            if not line.strip():
                continue
            raw = json.loads(line)
            if "registration" not in raw:
                continue
            message = replay_message(raw)
            registrations.append(message.node_id.lower())
            if any(node.node_type == Registration.NODE_TYPE_FUSION_NODE for node in message.registration.node_definition):
                continue
            edge_registrations.append(message.node_id.lower())
            output.write(json.dumps(to_json(message)) + "\n")
    return registrations, edge_registrations


def run_dstl(assembly, path):
    run = run_validator(assembly, path, stdout=subprocess.PIPE)
    if run.returncode not in (0, 1):
        raise ValueError(f"Dstl validator failed to execute (exit {run.returncode})")
    report = json.loads(run.stdout)
    if run.returncode != int(report["invalid"] > 0):
        raise ValueError("Dstl exit code disagrees with its reported result")
    return report


def recorder_timing(messages):
    """Verify the recorder's published cold start against its first ready transition in simulated UTC."""
    if len(messages) < 5 or messages[0].WhichOneof("content") != "registration":
        raise ValueError("Recorder fixture needs registration, waiting, ready, heartbeat and goodbye messages")
    registration, *statuses = messages
    if any(m.WhichOneof("content") != "status_report" or m.node_id.lower() != registration.node_id.lower()
           for m in statuses):
        raise ValueError("Recorder fixture must contain statuses from the registered node")
    body = registration.registration
    if [node.node_type for node in body.node_definition] != [Registration.NODE_TYPE_OTHER] or len(body.mode_definition) != 1:
        raise ValueError("Recorder must register one status-only software node and one mode")
    mode = body.mode_definition[0]
    if (mode.mode_name != "Recorder availability" or mode.mode_type != Registration.MODE_TYPE_DEFAULT or
            not mode.task.HasField("concurrent_tasks") or mode.task.concurrent_tasks != 0 or
            mode.task.command or mode.detection_definition):
        raise ValueError("Recorder must declare its status-only mode with zero task capacity")
    if any(s.status_report.mode != mode.mode_name or s.status_report.HasField("active_task_id") for s in statuses):
        raise ValueError("Recorder statuses must stay in the registered status-only mode")
    if len({s.status_report.report_id.upper() for s in statuses}) != len(statuses):
        raise ValueError("Recorder report IDs must be unique")
    start = registration.timestamp.ToNanoseconds()
    times = [status.timestamp.ToNanoseconds() for status in statuses]
    if times[0] != start or times != sorted(times):
        raise ValueError("Recorder status timestamps do not follow cold start")
    if statuses[-1].status_report.system != StatusReport.SYSTEM_GOODBYE or any(
        s.status_report.system != StatusReport.SYSTEM_OK for s in statuses[:-1]
    ):
        raise ValueError("Recorder fixture must end with one goodbye")

    def indicates(status, text):
        return any(
            entry.status_type == StatusReport.STATUS_TYPE_OTHER and entry.status_value == text
            for entry in status.status_report.status
        )

    if (statuses[0].status_report.info != StatusReport.INFO_NEW or
            not indicates(statuses[0], "Waiting for first replay frame")):
        raise ValueError("Initial status must record waiting for the first frame")
    ready = statuses[1]
    if ready.status_report.info != StatusReport.INFO_NEW or not indicates(ready, "Replay frame available"):
        raise ValueError("Recorder never announced the first available frame as new")
    interval = body.status_definition.status_interval
    if interval.units != Registration.TIME_UNITS_SECONDS or interval.value <= 0:
        raise ValueError("Recorder must declare a positive heartbeat cadence in seconds")
    cadence_ns = interval.value * 1_000_000_000
    for index, heartbeat in enumerate(statuses[2:-1], start=2):
        if heartbeat.status_report.info != StatusReport.INFO_UNCHANGED or not indicates(heartbeat, "Replay frame available"):
            raise ValueError("Recorder heartbeat must report continued availability")
        if times[index] - times[index - 1] != cadence_ns:
            raise ValueError("Recorder heartbeat differs from its declared cadence")
    goodbye = statuses[-1]
    if times[-1] - times[-2] > cadence_ns:
        raise ValueError("Recorder final heartbeat is overdue before goodbye")
    if goodbye.status_report.info != StatusReport.INFO_NEW or not indicates(goodbye, "Replay frame available"):
        raise ValueError("Recorder goodbye must close the ready state")
    nanoseconds = ready.timestamp.ToNanoseconds() - start
    settle = mode.settle_time
    if settle.units != Registration.TIME_UNITS_MILLISECONDS or nanoseconds <= 0 or settle.value * 1_000_000 != nanoseconds:
        raise ValueError("Recorder settle time differs from observed first-frame latency")
    return nanoseconds / 1_000_000


def check_recorder(assembly, recorder, work):
    with recorder.open(encoding="utf-8-sig") as source:
        raw = [json.loads(line) for line in source if line.strip()]
    wire = [replay_message(row) for row in raw]
    wire_file = work / "recorder-replay.ndjson"
    wire_file.write_text("".join(json.dumps(to_json(m)) + "\n" for m in wire), encoding="utf-8")
    result = {}
    for key, messages, path in (("export", [from_json(row) for row in raw], recorder), ("replay", wire, wire_file)):
        milliseconds = recorder_timing(messages)
        report = run_dstl(assembly, path)
        inventory = {"Registration": 1, "StatusReport": len(messages) - 1}
        if (report["harnessCommit"] != REVISION or report["messages"] != inventory or report["issues"] or
                report["invalid"] != 0 or report["valid"] != len(messages) or
                report["parsed"] != len(messages) or report["total"] != len(messages)):
            raise ValueError(f"Dstl rejected recorder {key} evidence: {report}")
        result[key] = {"dstlValid": report["valid"], "dstlInvalid": 0, "messages": inventory,
                       "observedSettleMilliseconds": milliseconds}
    if result["export"]["observedSettleMilliseconds"] != result["replay"]["observedSettleMilliseconds"]:
        raise ValueError("The bridge changed the recorded startup timing")
    return result


def issue_rows(counts):
    return [{"node": node, "rule": rule, "count": count} for (node, rule), count in sorted(counts.items())]


def compare_result(report, registrations, baseline):
    if report["harnessCommit"] != REVISION:
        raise ValueError("Validator revision differs from the pinned Dstl revision")
    if Counter(registrations) != Counter(baseline["registrations"]):
        raise ValueError("Registration node inventory differs from the one-wave fixture")
    total = report["total"]
    if (report["messages"] != baseline["messages"] or not total or
            total != sum(report["messages"].values()) or total != report["parsed"] or
            total != report["valid"] + report["invalid"]):
        raise ValueError("Incomplete or changed message inventory in Dstl report")
    if bool(report["issues"]) != bool(report["invalid"]):
        raise ValueError("Missing or inconsistent Dstl failure details")

    known = Counter((node, rule) for rule, nodes in baseline["knownIssues"].items() for node in nodes)
    actual = Counter()
    for rule, issue in report["issues"].items():
        by_node = issue["byNode"]
        if not by_node or sum(by_node.values()) != issue["occurrences"]:
            raise ValueError("Missing node attribution in Dstl failure details")
        for node, count in by_node.items():
            if type(count) is not int or count < 1:
                raise ValueError("Invalid occurrence count in Dstl failure details")
            actual[node.lower(), rule] += count
    return {
        "dstlValid": report["valid"], "dstlInvalid": report["invalid"],
        "known": issue_rows(actual & known), "unexpected": issue_rows(actual - known),
        "resolved": issue_rows(known - actual),
    }


def check(capture, recorder, harness):
    baseline = json.loads((TOOLS / "dstl-one-wave-baseline.json").read_text(encoding="utf-8"))
    if baseline["harnessCommit"] != REVISION:
        raise ValueError("Checked-in baseline belongs to a different Dstl revision")
    manifest = capture.with_name(capture.name + ".report.json")
    profile = check_capture(capture, manifest=manifest)
    if profile["outcome"] != "passed_profile_checks" or profile["file_integrity"] != "matched_manifest":
        raise ValueError(f"Capture or manifest failed verification: {profile['first_issue']}")
    if json.loads(manifest.read_text(encoding="utf-8"))["digest"] != baseline["gameplayDigest"]:
        raise ValueError("Gameplay digest differs from the one-wave fixture")
    with tempfile.TemporaryDirectory(prefix="dstl-regressions-") as tmp:
        work = Path(tmp)
        replay = work / "replay.ndjson"
        registrations, replay_nodes = write_replay_registrations(capture, replay)
        assembly = build_validator(harness, work)
        return {
            "harnessCommit": REVISION, "exportSha256": profile["sha256"],
            "recorder": check_recorder(assembly, recorder, work),
            "export": compare_result(run_dstl(assembly, capture), registrations, baseline["export"]),
            "replay": compare_result(run_dstl(assembly, replay), replay_nodes, baseline["replay"]),
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("capture", type=Path)
    parser.add_argument("--recorder", required=True, type=Path)
    parser.add_argument("--harness", required=True, type=Path)
    args = parser.parse_args()
    try:
        result = check(args.capture, args.recorder, args.harness)
    except (KeyError, TypeError, ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"Could not verify Dstl evidence: {error}\n")
    print(json.dumps(result, indent=2))
    raise SystemExit(1 if result["export"]["unexpected"] or result["replay"]["unexpected"] else 0)

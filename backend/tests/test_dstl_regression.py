"""Offline Dstl gate checks the independent validator's per-node results."""

import pytest

from sapient_msg.bsi_flex_335_v2_0.registration_pb2 import Registration
from sapient_msg.bsi_flex_335_v2_0.status_report_pb2 import StatusReport
from test_sapient_v2_protocol import registration, status
from tools.check_dstl_regressions import compare_result, recorder_timing
from tools.validate_dstl_capture import REVISION


RULE = "Registration.ModeDefinition[0].SettleTime.Value.NotEmptyValidator"
NODE = "241c40d7-e035-4951-b445-247d86f087ae"
SECOND_NODE = "60cb46bb-5b3f-49e5-b111-feb90a214208"


def expected():
    return {"messages": {"Registration": 1}, "registrations": [NODE], "knownIssues": {RULE: [NODE]}}


def observed(rule=RULE, node=NODE, count=1):
    return {
        "harnessCommit": REVISION, "total": 1, "parsed": 1,
        "valid": 0, "invalid": 1, "messages": {"Registration": 1},
        "issues": {rule: {"firstLine": 1, "occurrences": count, "byNode": {node: count}}},
    }


def test_gate_distinguishes_known_failure_from_actual_acceptance():
    result = compare_result(observed(), [NODE], expected())
    assert result["dstlInvalid"] == 1
    assert result["unexpected"] == result["resolved"] == []
    accepted = dict(observed(), valid=1, invalid=0, issues={})
    result = compare_result(accepted, [NODE], expected())
    assert result["dstlValid"] == 1
    assert result["unexpected"] == []
    assert result["resolved"] == [{"node": NODE, "rule": RULE, "count": 1}]


@pytest.mark.parametrize("report", [
    observed(node=SECOND_NODE), observed(rule=RULE.replace("[0]", "[1]")),
    observed(rule=RULE.replace("NotEmpty", "Equal")), observed(count=2),
])
def test_changed_node_field_rule_or_duplicate_is_a_regression(report):
    assert compare_result(report, [NODE], expected())["unexpected"]


@pytest.mark.parametrize(("report", "nodes"), [
    (dict(observed(), parsed=0), [NODE]),
    (dict(observed(), messages={}), [NODE]),
    (dict(observed(), issues={}), [NODE]),
    (dict(observed(), harnessCommit="other"), [NODE]),
    (observed(), []),
    (observed(), [SECOND_NODE]),
    (observed(), [NODE, NODE]),
])
def test_missing_or_inconsistent_evidence_cannot_pass(report, nodes):
    with pytest.raises(ValueError):
        compare_result(report, nodes, expected())


def recorder():
    announcement = registration()
    announcement.registration.node_definition[0].node_type = Registration.NODE_TYPE_OTHER
    mode = announcement.registration.mode_definition[0]
    mode.mode_name = "Recorder availability"
    mode.task.concurrent_tasks = 0
    duration = mode.settle_time
    duration.units, duration.value = Registration.TIME_UNITS_MILLISECONDS, 137
    waiting, ready, heartbeat, goodbye = status(), status(), status(), status("SYSTEM_GOODBYE")
    for index, msg in enumerate((waiting, ready, heartbeat, goodbye)):
        msg.status_report.mode = mode.mode_name
        msg.status_report.report_id = msg.status_report.report_id[:-1] + str(index)
        value = "Waiting for first replay frame" if index == 0 else "Replay frame available"
        msg.status_report.status.add(status_type=StatusReport.STATUS_TYPE_OTHER, status_value=value)
    ready.timestamp.nanos = 137_000_000
    heartbeat.status_report.info = StatusReport.INFO_UNCHANGED
    heartbeat.timestamp.FromNanoseconds(ready.timestamp.ToNanoseconds() + 5_000_000_000)
    goodbye.timestamp.seconds += 6
    return [announcement, waiting, ready, heartbeat, goodbye]


def test_recorder_settle_time_must_match_first_observed_transition():
    messages = recorder()
    assert recorder_timing(messages) == 137
    messages[0].registration.mode_definition[0].settle_time.value = 138
    with pytest.raises(ValueError, match="differs from observed"):
        recorder_timing(messages)


def test_recorder_unchanged_status_cannot_establish_the_first_ready_transition():
    messages = recorder()
    messages[2].status_report.info = StatusReport.INFO_UNCHANGED
    with pytest.raises(ValueError, match="as new"):
        recorder_timing(messages)


def test_recorder_rejects_duplicate_registration_and_missing_goodbye():
    messages = recorder()
    with pytest.raises(ValueError, match="statuses from the registered node"):
        recorder_timing([messages[0], *messages])
    messages[-1].status_report.system = StatusReport.SYSTEM_OK
    with pytest.raises(ValueError, match="end with one goodbye"):
        recorder_timing(messages)


def test_recorder_requires_heartbeat_at_declared_cadence():
    announcement, waiting, ready, heartbeat, goodbye = recorder()
    with pytest.raises(ValueError, match="heartbeat"):
        recorder_timing([announcement, waiting, ready, goodbye])
    heartbeat.timestamp.nanos -= 1
    with pytest.raises(ValueError, match="cadence"):
        recorder_timing([announcement, waiting, ready, heartbeat, goodbye])


def test_recorder_goodbye_cannot_hide_a_lost_heartbeat():
    messages = recorder()
    heartbeat, goodbye = messages[-2:]
    goodbye.timestamp.CopyFrom(heartbeat.timestamp)
    assert recorder_timing(messages) == 137
    goodbye.timestamp.seconds += 5
    assert recorder_timing(messages) == 137
    goodbye.timestamp.nanos += 1
    with pytest.raises(ValueError, match="final heartbeat"):
        recorder_timing(messages)


def test_recorder_rejects_reused_status_id_even_with_different_casing():
    messages = recorder()
    messages[3].status_report.report_id = messages[2].status_report.report_id.lower()
    with pytest.raises(ValueError, match="unique"):
        recorder_timing(messages)


@pytest.mark.parametrize("change", ["equipment", "capacity", "command", "detections", "mode", "active_task"])
def test_recorder_stays_a_status_only_software_node(change):
    messages = recorder()
    body = messages[0].registration
    mode = body.mode_definition[0]
    if change == "equipment":
        body.node_definition.add(node_type=Registration.NODE_TYPE_CAMERA)
    elif change == "capacity":
        mode.task.concurrent_tasks = 1
    elif change == "command":
        mode.task.command.add()
    elif change == "detections":
        mode.detection_definition.add()
    elif change == "mode":
        messages[3].status_report.mode = "Other mode"
    else:
        messages[3].status_report.active_task_id = messages[3].status_report.report_id
    with pytest.raises(ValueError, match="status-only"):
        recorder_timing(messages)

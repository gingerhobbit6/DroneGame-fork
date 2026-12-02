"""Checks for complete simulation captures and bounded Messages tab exports."""

import json
import hashlib

import pytest
from google.protobuf.json_format import MessageToDict

from test_sapient_v2_protocol import NODE_ID, ULID, ack, error, registration, status
from tools.validate_sapient_v2 import check_capture


def audit(tmp_path, *messages, **options):
    path = tmp_path / "capture.ndjson"
    path.write_text("\n".join(json.dumps(message) for message in messages), encoding="utf-8")
    return check_capture(path, **options)


def row(message):
    return MessageToDict(message, use_integers_for_enums=True)


def detection():
    return {
        "nodeId": NODE_ID, "timestamp": "2026-11-24T12:00:00Z",
        "detectionReport": {
            "reportId": ULID[:-1] + "W", "objectId": ULID,
            "rangeBearing": {"azimuth": 0, "coordinateSystem": 1, "datum": 1},
        },
    }


def test_canonical_protojson_and_interleaved_nodes(tmp_path):
    second = "2c76fc57-b3ac-4be7-abd0-b1087920c670"
    reg2 = {**row(registration()), "nodeId": second}
    ack2 = {**row(ack()), "destinationId": second.upper()}
    status2 = {**row(status()), "nodeId": second}
    status2["statusReport"]["reportId"] = ULID[:-1] + "X"
    result = audit(tmp_path, row(registration()), reg2, ack2, status2,
                   row(ack()), row(status()), detection())
    assert result["parsed"] == 7
    assert result["initialisations"] == 2
    assert result["issues"] == result["unverified"] == {}


@pytest.mark.parametrize("partial", [False, True])
def test_reports_without_context(tmp_path, partial):
    result = audit(tmp_path, detection(), partial=partial)
    assert result["unverified" if partial else "issues"] == {"MISSING_REGISTRATION": 1}
    assert not result["issues" if partial else "unverified"]


def test_ordering_after_registration_still_checked_in_partial_file(tmp_path):
    result = audit(tmp_path, row(registration()), row(status()), row(ack()), detection(), partial=True)
    assert result["issues"] == {"REPORT_BEFORE_ACK": 1, "DETECTION_BEFORE_INITIAL_STATUS": 1}
    assert result["unverified"] == {"MISSING_INITIAL_STATUS": 1}


def test_rejected_node_can_register_again(tmp_path):
    initial_status = row(status())
    last_status = row(status("SYSTEM_GOODBYE"))
    last_status["statusReport"]["reportId"] = ULID[:-1] + "Y"
    result = audit(tmp_path, row(registration()), row(ack(False)), detection(),
                   row(registration()), row(ack()), initial_status, last_status,
                   row(status()))
    assert result["initialisations"] == 1
    assert result["issues"] == {"REPORT_AFTER_REJECTION": 1, "DUPLICATE_REPORT_ID": 1, "REPORT_AFTER_GOODBYE": 1}


def test_partial_ack_at_start_preserves_observed_rejection(tmp_path):
    result = audit(tmp_path, row(ack(False)), detection(), partial=True)
    assert result["unverified"] == {"MISSING_REGISTRATION": 1}
    assert result["issues"] == {"REPORT_AFTER_REJECTION": 1}


def test_partial_accepted_ack_and_status_do_not_prove_complete_startup(tmp_path):
    result = audit(tmp_path, row(ack()), row(status()), detection(), partial=True)
    assert result["unverified"] == {"MISSING_REGISTRATION": 1}
    assert result["initialisations"] == 0
    assert not result["issues"]


def test_unfinished_initialisation_and_wrong_version(tmp_path):
    reg = row(registration())
    reg["registration"]["icdVersion"] = "BSI_Flex_335_v2.0"
    assert audit(tmp_path, reg)["issues"] == {"ICD_VERSION": 1, "MISSING_ACK": 1}
    assert audit(tmp_path, row(registration()), row(ack()))["issues"] == {"MISSING_INITIAL_STATUS": 1}


def test_duplicate_report_id_ignores_ulid_letter_case(tmp_path):
    report = row(status())
    report["statusReport"]["reportId"] = ULID.lower()
    result = audit(tmp_path, row(registration()), row(ack()), row(status()), report)
    assert result["issues"] == {"DUPLICATE_REPORT_ID": 1}


def test_detects_wrong_class_parent_even_when_names_exist(tmp_path):
    reg = row(registration())
    mode = reg["registration"]["modeDefinition"][0]
    mode["detectionDefinition"] = [{"locationType": {"locationUnits": 1, "locationDatum": 1},
                                    "detectionClassDefinition": [{"classDefinition": [
        {"type": "sapient_core:Animal", "subClass": [{"level": 1, "type": "sapient_core:Bird"}]},
        {"type": "sapient_core:Air vehicle"},
    ]}]}]
    report = detection()
    report["detectionReport"]["classification"] = [
        {"type": "sapient_core:Air vehicle", "subClass": [{"level": 1, "type": "sapient_core:Bird"}]}
    ]
    result = audit(tmp_path, reg, row(ack()), row(status()), report)
    assert result["issues"] == {"CLASS_OUTSIDE_GAME_PROFILE": 1, "UNDECLARED_CLASS": 1}


def test_empty_capture(tmp_path):
    assert audit(tmp_path)["issues"] == {"EMPTY_CAPTURE": 1}


def test_error_answers_a_pending_registration(tmp_path):
    result = audit(tmp_path, row(registration()), row(error()), detection())
    assert result["issues"] == {"REPORT_AFTER_REJECTION": 1}


def test_invalid_message_does_not_consume_the_next_line(tmp_path):
    path = tmp_path / "capture.ndjson"
    path.write_text("{broken json\n" + json.dumps(row(status())), encoding="utf-8")
    result = check_capture(path, partial=True)
    assert result["outcome"] == "failed"
    assert result["parsed"] == 1
    assert result["issues"] == {"PROTOBUF_OR_FIELD_RULE": 1}
    assert result["first_issue"]["PROTOBUF_OR_FIELD_RULE"].startswith("line 1:")
    assert result["unverified"] == {"MISSING_REGISTRATION": 1}


def test_manifest_identifies_truncation_after_initialisation_and_same_length_edits(tmp_path):
    messages = [row(registration()), row(ack()), row(status()), detection()]
    audit(tmp_path, *messages)
    capture = tmp_path / "capture.ndjson"
    manifest = tmp_path / "capture.ndjson.report.json"
    manifest.write_text(json.dumps({
        "sha256": hashlib.sha256(capture.read_bytes()).hexdigest(),
        "projected": 4, "total": 6, "excluded": {"DELIBERATE_FAULT": 2},
    }), encoding="utf-8")
    assert check_capture(capture, manifest=manifest)["file_integrity"] == "matched_manifest"
    assert audit(tmp_path, *messages[:3])["file_integrity"] == "unchecked"
    assert check_capture(capture, manifest=manifest)["issues"] == {"CAPTURE_MANIFEST_MISMATCH": 1}
    audit(tmp_path, *messages)
    with capture.open("ab") as stream:
        stream.write(b"\n")
    assert check_capture(capture, manifest=manifest)["issues"] == {"CAPTURE_MANIFEST_MISMATCH": 1}


def test_invalid_or_missing_manifest_fails_closed(tmp_path):
    audit(tmp_path, row(registration()), row(ack()), row(status()))
    capture, manifest = tmp_path / "capture.ndjson", tmp_path / "manifest.json"
    assert check_capture(capture, manifest=manifest)["outcome"] == "failed"
    manifest.write_text('{"projected":3}', encoding="utf-8")
    assert check_capture(capture, manifest=manifest)["issues"] == {"INVALID_CAPTURE_MANIFEST": 1}

"""Audit complete simulation captures or retained-log fragments against the v2 replay profile."""

import argparse
import hashlib
import json
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.sapient_v2.codec import from_json  # noqa: E402
from sapient_msg.bsi_flex_335_v2_0.status_report_pb2 import StatusReport  # noqa: E402

AIR = "sapient_core:Air vehicle"
ANIMAL = "sapient_core:Animal"
PROFILE_PATHS = {
    (AIR,), (AIR, "sapient_core:UAV rotary wing"), (AIR, "sapient_core:UAV fixed wing"),
    (ANIMAL,), (ANIMAL, "sapient_core:Bird"),
}
BEHAVIOURS = {"Walking", "Running", "Crawling", "Climbing", "Digging", "Throwing", "Loitering", "Active", "Passive", "Other"}
REPORT_PHASE_ERRORS = {
    "pending": "REPORT_BEFORE_ACK",
    "closed": "REPORT_AFTER_GOODBYE",
    "rejected": "REPORT_AFTER_REJECTION",
}


def class_paths(classes, prefix=()):
    for item in classes:
        path = (*prefix, item.type)
        yield path
        yield from class_paths(item.sub_class, path)


@dataclass
class Node:
    phase: str
    modes: dict = field(default_factory=dict)
    mode: str = ""
    saw_registration: bool = False
    line: int = 0


class CaptureAudit:
    def __init__(self, partial):
        self.partial = partial
        self.nodes = {}
        self.report_ids = set()
        self.counts = Counter()
        self.issues = Counter()
        self.unverified = Counter()
        self.first_issue = {}
        self.first_unverified = {}
        self.initialisations = 0

    def record(self, code, line, detail, *, missing=False):
        if missing and self.partial:
            counter, first = self.unverified, self.first_unverified
        else:
            counter, first = self.issues, self.first_issue
        counter[code] += 1
        location = "capture" if line is None else f"line {line}"
        first.setdefault(code, f"{location}: {detail}")

    def node_for(self, node_id, line):
        if node_id not in self.nodes:
            self.record("MISSING_REGISTRATION", line, node_id, missing=True)
            self.nodes[node_id] = Node("unknown")
        return self.nodes[node_id]

    def register(self, node_id, body, line):
        if body.icd_version != "BSI Flex 335 v2.0":
            self.record("ICD_VERSION", line, body.icd_version)
        modes = {}
        for mode in body.mode_definition:
            modes[mode.mode_name] = {
                path for definition in mode.detection_definition
                for group in definition.detection_class_definition
                for path in class_paths(group.class_definition)
            }
        self.nodes[node_id] = Node("pending", modes=modes, saw_registration=True, line=line)

    def acknowledge(self, message, line):
        destination = message.destination_id.lower()
        node = self.node_for(destination, line)
        if node.phase not in {"unknown", "pending"}:
            self.record("UNEXPECTED_ACK", line, destination)
            return
        node.phase = "accepted" if message.registration_ack.acceptance else "rejected"
        node.line = line

    def report(self, message, kind, line):
        body = getattr(message, kind)
        report_id = body.report_id.upper()
        if report_id in self.report_ids:
            self.record("DUPLICATE_REPORT_ID", line, report_id)
        self.report_ids.add(report_id)
        node_id = message.node_id.lower()
        node = self.node_for(node_id, line)
        if node.phase in REPORT_PHASE_ERRORS:
            self.record(REPORT_PHASE_ERRORS[node.phase], line, node_id)
            return
        if kind == "status_report":
            if node.saw_registration and body.mode not in node.modes:
                self.record("UNDECLARED_MODE", line, body.mode)
            if node.phase == "accepted" and node.saw_registration:
                self.initialisations += 1
            node.mode = body.mode
            node.phase = "closed" if body.system == StatusReport.SYSTEM_GOODBYE else "active"
            return
        if node.phase == "accepted":
            self.record("DETECTION_BEFORE_INITIAL_STATUS", line, node_id)
        paths = set(class_paths(body.classification))
        if unknown := paths - PROFILE_PATHS:
            self.record("CLASS_OUTSIDE_GAME_PROFILE", line, sorted(unknown))
        if node.mode in node.modes and (unknown := paths - node.modes[node.mode]):
            self.record("UNDECLARED_CLASS", line, sorted(unknown))
        if any(item.type not in BEHAVIOURS for item in body.behaviour):
            self.record("NON_CORE_BEHAVIOUR", line, node_id)

    def observe(self, message, line):
        kind = message.WhichOneof("content")
        self.counts[kind] += 1
        if kind == "registration":
            self.register(message.node_id.lower(), message.registration, line)
        elif kind == "registration_ack":
            self.acknowledge(message, line)
        elif kind in {"status_report", "detection_report"}:
            self.report(message, kind, line)
        elif kind == "error":
            node = self.nodes.get(message.destination_id.lower())
            if node and node.phase == "pending":
                node.phase = "rejected"

    def finish(self):
        for node_id, node in self.nodes.items():
            if node.phase in {"pending", "accepted"}:
                code = "MISSING_ACK" if node.phase == "pending" else "MISSING_INITIAL_STATUS"
                self.record(code, node.line, node_id, missing=True)
        if self.counts and not self.nodes:
            self.record("MISSING_REGISTRATION", 1, "no node startup observed", missing=True)


def verify_manifest(path, checksum, lines, audit):
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
        projected = report["projected"]
        total = report["total"]
        excluded = report["excluded"]
        expected_hash = bytes.fromhex(report["sha256"])
        if len(expected_hash) != 32 or not isinstance(excluded, dict):
            raise ValueError("expected a SHA-256 digest and exclusion counts")
        for count in (total, projected, *excluded.values()):
            if type(count) is not int or count < 0:
                raise ValueError("counts must be non-negative integers")
    except (OSError, KeyError, TypeError, ValueError, RecursionError) as error:
        audit.record("INVALID_CAPTURE_MANIFEST", None, error)
        return "invalid_manifest"
    if projected != lines or total != projected + sum(excluded.values()) or expected_hash != checksum:
        audit.record("CAPTURE_MANIFEST_MISMATCH", None, "File digest, line count or exclusion accounting differs")
        return "mismatch"
    return "matched_manifest"


def check_capture(path: Path, *, partial=False, manifest: Path | None = None) -> dict:
    audit = CaptureAudit(partial)
    checksum = hashlib.sha256()
    lines = 0
    with path.open("rb") as source:
        for number, line in enumerate(source, 1):
            checksum.update(line)
            if not line.strip():
                continue
            lines += 1
            try:
                message = from_json(json.loads(line.decode("utf-8-sig" if number == 1 else "utf-8")))
            except (ValueError, RecursionError) as error:
                audit.record("PROTOBUF_OR_FIELD_RULE", number, error)
                continue
            audit.observe(message, number)
    if not lines:
        audit.record("EMPTY_CAPTURE", 1, "no messages")
    audit.finish()
    integrity = verify_manifest(manifest, checksum.digest(), lines, audit) if manifest is not None else "unchecked"
    outcome = "failed" if audit.issues else "incomplete" if audit.unverified else "passed_profile_checks"
    return {
        "input": str(path), "partial": partial, "outcome": outcome, "file_integrity": integrity,
        "sha256": checksum.hexdigest(), "lines": lines, "parsed": sum(audit.counts.values()),
        "counts": dict(audit.counts), "initialisations": audit.initialisations,
        "issues": dict(audit.issues), "first_issue": audit.first_issue,
        "unverified": dict(audit.unverified), "first_unverified": audit.first_unverified,
        "scope": "Checks on supplied messages only: pinned proto, selected fields, simulation startup, IDs, modes and game taxonomy",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    parser.add_argument("--partial", action="store_true", help="classify missing capture context as incomplete (exit 2)")
    parser.add_argument("--manifest", type=Path, help="verify the fixture producer's SHA-256 digest and capture counts")
    args = parser.parse_args()
    result = check_capture(args.capture, partial=args.partial, manifest=args.manifest)
    print(json.dumps(result, indent=2))
    raise SystemExit({"failed": 1, "incomplete": 2, "passed_profile_checks": 0}[result["outcome"]])

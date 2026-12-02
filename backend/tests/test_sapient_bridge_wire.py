"""Actual WebSocket to local TCP peer interoperability checks."""

import socket
import struct
import threading
from copy import deepcopy

from app.sapient_v2.codec import from_json
from sapient_msg.bsi_flex_335_v2_0.sapient_message_pb2 import SapientMessage
from test_sapient_bridge import NODE, URL, connected, ws_headers

LETTERED_NODE = "abcdef12-3456-4789-abcd-0123456789ab"


def wire_message(kind, node_id=NODE):
    envelope = {"timestamp": "2026-11-24T12:00:00Z", "node_id": node_id}
    if kind == "registration":
        envelope["additional_information"] = "Fixture annotation"
        envelope[kind] = {
            "node_definition": [{"node_type": "NODE_TYPE_RADAR"}],
            "icd_version": "BSI Flex 335 v2.0",
            "capabilities": [{"category": "Radar", "type": "Detection"}],
            "status_definition": {"status_interval": {"units": "TIME_UNITS_SECONDS", "value": 5}},
            "mode_definition": [{
                "mode_name": "Detect", "mode_type": "MODE_TYPE_DEFAULT",
                "settle_time": {"units": "TIME_UNITS_SECONDS", "value": 0},
                "task": {"region_definition": {
                    "region_type": ["REGION_TYPE_AREA_OF_INTEREST"],
                    "region_area": [{
                        "location_units": "LOCATION_COORDINATE_SYSTEM_LAT_LNG_DEG_M",
                        "location_datum": "LOCATION_DATUM_WGS84_E",
                    }],
                }},
            }],
            "config_data": [{"manufacturer": "Test", "model": "Radar"}],
        }
        first = envelope[kind]["mode_definition"][0]
        first["mode_parameter"] = [{"type": "Fixture", "value": "Example"}]
        task = first["task"]
        task["concurrent_tasks"] = 2
        task["command"] = [{
            "type": "COMMAND_TYPE_MODE_CHANGE", "units": "Mode name",
            "completion_time": {"units": "TIME_UNITS_SECONDS", "value": 1},
        }]
        task["region_definition"].update({
            "class_filter_definition": [{"type": "Fixture class"}],
            "behaviour_filter_definition": [{"type": "Fixture behaviour"}],
            "settle_time": {"units": "TIME_UNITS_SECONDS", "value": 3},
        })
        second = deepcopy(first)
        second.update(mode_name="Secondary", mode_type="MODE_TYPE_PERMANENT")
        envelope[kind]["mode_definition"].append(second)
    elif kind == "status_report":
        envelope[kind] = {
            "report_id": "01ARZ3NDEKTSV4RRFFQ69G5FAV", "system": "SYSTEM_OK",
            "info": "INFO_NEW", "mode": "Detect", "active_task_id": "01ARZ3NDEKTSV4RRFFQ69G5FAZ",
        }
    elif kind == "detection_report":
        envelope[kind] = {
            "report_id": "01ARZ3NDEKTSV4RRFFQ69G5FAW", "object_id": "01ARZ3NDEKTSV4RRFFQ69G5FAX",
            "task_id": "01ARZ3NDEKTSV4RRFFQ69G5FAZ",
            "location": {"x": -1, "y": 52, "z": 100,
                         "coordinate_system": "LOCATION_COORDINATE_SYSTEM_LAT_LNG_DEG_M",
                         "datum": "LOCATION_DATUM_WGS84_E"},
        }
    return envelope


def test_registration_rejects_a_fusion_role_in_any_position(tmp_path, monkeypatch):
    envelope = wire_message("registration")
    envelope["registration"]["node_definition"].append({"node_type": "NODE_TYPE_FUSION_NODE"})
    with connected(tmp_path, monkeypatch) as client:
        with client.websocket_connect(URL, headers=ws_headers(client)) as ws:
            assert ws.receive_json()["kind"] == "ready"
            ws.send_json({"source": "real-map-pack", "message": envelope})
            assert ws.receive_json()["code"] == "FUSION_UNSUPPORTED"


def test_registration_uuid_casing_cannot_create_a_second_node(tmp_path, monkeypatch):
    with connected(tmp_path, monkeypatch) as client:
        with client.websocket_connect(URL, headers=ws_headers(client)) as ws:
            assert ws.receive_json()["kind"] == "ready"
            ws.send_json({"source": "real-map-pack", "message": wire_message("registration", LETTERED_NODE)})
            assert ws.receive_json()["kind"] == "accepted"
            ws.send_json({"source": "real-map-pack", "message": wire_message("registration", LETTERED_NODE.upper())})
            assert ws.receive_json()["code"] == "ALREADY_REGISTERED"


def test_websocket_to_local_tcp_peer_uses_ordered_protobuf_frames(tmp_path, monkeypatch):
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    listener.settimeout(5)
    observed = []
    errors = []
    sender_ids = {
        "registration": LETTERED_NODE.upper(),
        "status_report": LETTERED_NODE,
        "detection_report": "ABcdEF12-3456-4789-aBcD-0123456789Ab",
    }

    def read_exact(conn, size):
        chunks = bytearray()
        while len(chunks) < size:
            part = conn.recv(size - len(chunks))
            if not part:
                raise EOFError("peer closed before frame")
            chunks.extend(part)
        return bytes(chunks)

    def read_one(conn):
        (size,) = struct.unpack("<I", read_exact(conn, 4))
        packet = SapientMessage()
        packet.ParseFromString(read_exact(conn, size))
        return packet

    def peer():
        try:
            with listener.accept()[0] as conn:
                conn.settimeout(5)
                observed.append(read_one(conn))
                ack = from_json({"timestamp": "2026-11-24T12:00:00Z",
                                 "node_id": "22222222-2222-4222-8222-222222222222",
                                 "destination_id": LETTERED_NODE, "registration_ack": {"acceptance": True}})
                payload = ack.SerializeToString()
                conn.sendall(struct.pack("<I", len(payload)) + payload)
                observed.append(read_one(conn))
                observed.append(read_one(conn))
        except Exception as error:
            errors.append(error)

    thread = threading.Thread(target=peer, daemon=True)
    thread.start()
    try:
        with connected(tmp_path, monkeypatch, port=listener.getsockname()[1]) as client:
            with client.websocket_connect(URL, headers=ws_headers(client)) as ws:
                assert ws.receive_json() == {"kind": "ready"}
                for kind, sender_id in sender_ids.items():
                    ws.send_json({"source": "real-map-pack", "message": wire_message(kind, sender_id)})
                    assert ws.receive_json() == {"kind": "accepted", "type": kind, "node_id": sender_id}
                thread.join(5)
        assert not errors
        assert [packet.WhichOneof("content") for packet in observed] == [
            "registration", "status_report", "detection_report",
        ]
        assert [packet.node_id for packet in observed] == list(sender_ids.values())
        assert observed[0].timestamp.ToJsonString() == "2026-11-24T12:00:00Z"
        assert "simulated replay" in observed[0].additional_information.lower()
        assert "Fixture annotation" in observed[0].additional_information
        source = from_json(wire_message("registration"))
        assert len(observed[0].registration.mode_definition) == 2
        for index, mode in enumerate(observed[0].registration.mode_definition):
            assert mode.task.HasField("concurrent_tasks") and mode.task.concurrent_tasks == 0
            assert not mode.mode_parameter and not mode.task.command
            region = mode.task.region_definition
            assert not region.class_filter_definition and not region.behaviour_filter_definition
            assert not region.HasField("settle_time")
            source_region = source.registration.mode_definition[index].task.region_definition
            assert region.region_type == source_region.region_type
            assert region.region_area == source_region.region_area
        assert not observed[1].status_report.HasField("active_task_id")
        assert not observed[2].detection_report.HasField("task_id")
    finally:
        listener.close()
        thread.join(5)


def test_clean_websocket_close_sends_new_lifecycle_goodbye(tmp_path, monkeypatch):
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    listener.settimeout(5)
    observed = []
    ready = threading.Event()
    errors = []

    def read_one(conn):
        length = struct.unpack("<I", conn.recv(4))[0]
        payload = bytearray()
        while len(payload) < length:
            payload.extend(conn.recv(length - len(payload)))
        packet = SapientMessage()
        packet.ParseFromString(bytes(payload))
        return packet

    def peer():
        try:
            with listener.accept()[0] as conn:
                conn.settimeout(5)
                observed.append(read_one(conn))
                ack = from_json({"timestamp": "2026-11-24T12:00:00Z",
                                 "node_id": "22222222-2222-4222-8222-222222222222",
                                 "destination_id": NODE, "registration_ack": {"acceptance": True}})
                payload = ack.SerializeToString()
                conn.sendall(struct.pack("<I", len(payload)) + payload)
                observed.append(read_one(conn))
                ready.set()
                observed.append(read_one(conn))
        except Exception as error:
            errors.append(error)

    thread = threading.Thread(target=peer, daemon=True)
    thread.start()
    try:
        with connected(tmp_path, monkeypatch, port=listener.getsockname()[1]) as client:
            with client.websocket_connect(URL, headers=ws_headers(client)) as ws:
                ws.receive_json()
                for kind in ("registration", "status_report"):
                    ws.send_json({"source": "real-map-pack", "message": wire_message(kind)})
                    assert ws.receive_json()["kind"] == "accepted"
                assert ready.wait(5)
        thread.join(5)
        assert not errors
        assert len(observed) == 3
        assert observed[2].status_report.system == 5
        assert observed[2].status_report.report_id != observed[1].status_report.report_id
        assert observed[2].timestamp != observed[1].timestamp
        assert not observed[2].status_report.HasField("active_task_id")
    finally:
        listener.close()
        thread.join(5)

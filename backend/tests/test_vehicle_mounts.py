"""Real saved loadouts retain one carrier identity and reject impossible fits."""

import copy
import json
import re
from pathlib import Path

import pytest
from conftest import SPEC, laydown, run
from pydantic import ValidationError

from app.schemas import LaydownSpec, PatrolVehicle, SystemId, VehicleName


def mounted(slot="primary", system="jammer", **overrides):
    return {
        "id": system, "x": 25, "z": 25, "uplink": None, "cellBand": "B8", "jam": None,
        "vehicle": "hilux", "carrierId": "carrier-1", "mountSlot": slot, **overrides,
    }


def loadout():
    return [mounted(), mounted("sensor_front", "rf_s"),
            mounted("sensor_rear", "radar_s", settings={"panels": 1, "arc": 90})]


def column(mounts=None, **overrides):
    return [{"vehicle": "jackal", "gap": 40, "side": -10, "mounts": mounts if mounts is not None else [
        {"slot": "primary", "system": "jammer_s"},
        {"slot": "sensor_front", "system": "camera_s", "settings": {"mount": 2.7}},
        {"slot": "light", "system": "gun_s"},
    ], **overrides}]


@pytest.mark.parametrize("path,body", [("laydowns", laydown), ("runs", run)])
def test_grouped_vehicles_and_multi_device_patrols_round_trip(client, path, body):
    spec = {**copy.deepcopy(SPEC), "structures": loadout(), "patrolColumn": column(),
            "patrol": [[10, 10], [30, 10]]}
    response = client.post(f"/api/v1/{path}", json=body(spec=spec))
    assert response.status_code == 201, response.text
    saved = client.get(f"/api/v1/{path}/{response.json()['id']}").json()
    assert saved["spec"] == spec


def test_two_identical_devices_use_distinct_positions():
    rows = [mounted("sensor_front", "rf_s"), mounted("sensor_rear", "rf_s")]
    parsed = LaydownSpec.model_validate({**SPEC, "structures": rows})
    assert parsed.model_dump()["structures"] == rows


def test_separate_carriers_at_the_same_position_are_not_merged():
    rows = [mounted(), mounted(carrierId="carrier-2")]
    assert len(LaydownSpec.model_validate({**SPEC, "structures": rows}).structures) == 2


def test_legacy_vehicles_stay_independent_and_keep_their_serialised_shape(client):
    rows = [{k: v for k, v in mounted().items() if k not in {"carrierId", "mountSlot"}}] * 2
    legacy_column = [{"vehicle": "lorry", "system": "radar_giraffe", "gap": 40}]
    spec = {**SPEC, "structures": rows, "patrol": [[10, 10], [20, 20]], "patrolColumn": legacy_column}
    response = client.post("/api/v1/laydowns", json=laydown(spec=spec))
    assert response.status_code == 201, response.text
    assert response.json()["spec"] == spec


@pytest.mark.parametrize("overrides", [
    {"carrierId": None}, {"mountSlot": None}, {"vehicle": None},
    {"carrierId": ""}, {"carrierId": "x" * 65}, {"carrierId": "../carrier"},
    {"carrierId": "__proto__"}, {"carrierId": "constructor"}, {"carrierId": 3},
    {"mountSlot": "constructor"}, {"mountSlot": "unknown"}, {"mountSlot": "x" * 33},
    {"mountSlot": "sensor_front", "id": "gun_hmg"},
    {"id": "missile_l"}, {"vehicle": "van", "id": "gun_hmg"},
    {"mountSlot": "sensor_front", "id": "radar_s", "settings": {"panels": 2}},
    {"mountSlot": "sensor_front", "id": "radar_s", "settings": {"panels": True}},
    {"mountSlot": "sensor_front", "id": "radar_s", "settings": {"panels": "1"}},
    {"settings": {"panels": 0}}, {"settings": {"panels": 1.5}}, {"settings": {"panels": 5}},
])
def test_invalid_mounted_systems_are_refused_without_saving(client, overrides):
    response = client.post("/api/v1/laydowns", json=laydown(spec={**SPEC, "structures": [mounted(**overrides)]}))
    assert response.status_code == 422, response.text[:400]
    assert client.get("/api/v1/laydowns").json() == []


@pytest.mark.parametrize("second", [
    mounted(),
    mounted("sensor_front", "rf_s", vehicle="boxer"),
    mounted("sensor_front", "rf_s", x=25.01),
    mounted("sensor_front", "rf_s", z=26),
])
def test_one_carrier_cannot_have_conflicting_identity_position_or_slots(second):
    with pytest.raises(ValidationError):
        LaydownSpec.model_validate({**SPEC, "structures": [mounted(), second]})


def test_primary_footprint_reservations_apply_to_saved_groups():
    rows = [mounted(system="missile_rr"), mounted("sensor_rear", "rf_s")]
    with pytest.raises(ValidationError):
        LaydownSpec.model_validate({**SPEC, "structures": rows})
    rows[1]["mountSlot"] = "sensor_front"
    assert len(LaydownSpec.model_validate({**SPEC, "structures": rows}).structures) == 2


def test_large_turret_reserves_all_auxiliary_positions():
    rows = [mounted(system="gun_skyranger", vehicle="boxer"),
            mounted("sensor_front", "rf_s", vehicle="boxer")]
    with pytest.raises(ValidationError):
        LaydownSpec.model_validate({**SPEC, "structures": rows})


@pytest.mark.parametrize("parked", [True, False])
def test_footprint_reservations_belong_to_the_primary_position(parked):
    mounts = [{"slot": "sensor_front", "system": "radar_s"},
              {"slot": "sensor_rear", "system": "rf_s"}]

    def spec_for(assignments):
        if parked:
            return {**SPEC, "structures": [mounted(row["slot"], row["system"]) for row in assignments]}
        return {**SPEC, "patrol": [[10, 10], [30, 10]],
                "patrolColumn": column(assignments, vehicle="hilux")}

    # The front compact panel does not sweep from the main bed position.
    spec = spec_for(mounts)
    assert LaydownSpec.model_validate(spec).model_dump() == spec
    mounts[0]["slot"] = "primary"
    with pytest.raises(ValidationError):
        LaydownSpec.model_validate(spec_for(mounts))


@pytest.mark.parametrize("mounts,overrides", [
    ([], {}), ([{"slot": "primary", "system": "jammer_s"}] * 5, {}),
    ([{"slot": "primary", "system": "jammer_s"}] * 4, {}),
    ([{"slot": "primary", "system": "jammer_s"}] * 2, {}),
    ([{"slot": "light", "system": "missile_s"}], {}),
    ([{"slot": "sensor_front", "system": "radar_l"}], {}),
    ([{"slot": "unknown", "system": "rf_s"}], {}),
    ([{"slot": "constructor", "system": "rf_s"}], {}),
    ([{"slot": "primary", "system": "unknown"}], {}),
    ([{"slot": "primary", "system": "jammer_s", "url": "https://example.invalid/model"}], {}),
    ([{"slot": "primary", "system": "jammer_s", "settings": []}], {}),
    ([{"slot": "primary", "system": "jammer_s", "settings": {"x": "https://bad.invalid"}}], {}),
    ([{"slot": "primary", "system": "jammer_s"}], {"system": "jammer_s"}),
    ([{"slot": "primary", "system": "missile_rr"}, {"slot": "light", "system": "gun_s"}], {}),
    ([{"slot": "sensor_front", "system": "radar_s", "settings": {"panels": 2}}], {}),
    ([{"slot": "sensor_front", "system": "radar_s", "settings": {"panels": True}}], {}),
])
def test_invalid_patrol_loadouts_are_refused(client, mounts, overrides):
    spec = {**SPEC, "patrol": [[10, 10], [30, 10]], "patrolColumn": column(mounts, **overrides)}
    response = client.post("/api/v1/laydowns", json=laydown(spec=spec))
    assert response.status_code == 422, response.text


def test_patrol_requires_exactly_one_loadout_representation():
    for row in [{"vehicle": "hilux", "gap": 0}, {"vehicle": "mule", "system": "gun_skyranger", "gap": 0}]:
        with pytest.raises(ValidationError):
            LaydownSpec.model_validate({**SPEC, "patrolColumn": [row]})


def test_the_system_limit_counts_all_patrol_slots_as_well_as_parked_devices():
    rows = [{**SPEC["structures"][0], "x": index} for index in range(198)]
    patrol = {"patrol": [[10, 10], [30, 10]], "patrolColumn": column()}
    with pytest.raises(ValidationError):
        LaydownSpec.model_validate({**SPEC, "structures": rows, **patrol})
    parsed = LaydownSpec.model_validate({**SPEC, "structures": rows[:197], **patrol})
    assert len(parsed.structures) == 197


@pytest.mark.parametrize("path,body", [("laydowns", laydown), ("runs", run)])
@pytest.mark.parametrize("parked", [199, 200])
def test_legacy_default_patrol_cannot_bypass_the_device_limit(client, path, body, parked):
    rows = [{**SPEC["structures"][0], "x": index} for index in range(parked)]
    spec = {**SPEC, "structures": rows, "patrol": [[10, 10], [30, 10]]}
    response = client.post(f"/api/v1/{path}", json=body(spec=spec))
    assert response.status_code == 422, response.text[:400]
    saved = client.get(f"/api/v1/{path}").json()
    assert saved == [] if path == "laydowns" else saved["items"] == []


def test_exact_limit_legacy_patrol_preserves_the_omitted_column():
    rows = [{**SPEC["structures"][0], "x": index} for index in range(198)]
    spec = {**SPEC, "structures": rows, "patrol": [[10, 10], [30, 10]]}
    assert LaydownSpec.model_validate(spec).model_dump() == spec


def test_inactive_patrol_column_does_not_consume_device_capacity():
    rows = [{**SPEC["structures"][0], "x": index} for index in range(200)]
    spec = {**SPEC, "structures": rows, "patrolColumn": column()}
    assert LaydownSpec.model_validate(spec).model_dump() == spec


def test_legacy_patrol_device_count_matches_the_frontend_default():
    from app.schemas import LEGACY_PATROL_DEVICE_COUNT

    patrol_file = Path(__file__).resolve().parents[2] / "frontend/src/sim/config/patrol.js"
    match = re.search(r"^\s+column: (\[.+\]),$", patrol_file.read_text(encoding="utf-8"), re.MULTILINE)
    assert match, "Update the parity check if the default column representation changes"
    assert len(re.findall(r"\bsystem:\s*'\w+'", match.group(1))) == LEGACY_PATROL_DEVICE_COUNT


def test_invalid_replacement_cannot_overwrite_a_valid_saved_vehicle(client):
    good = laydown(spec={**SPEC, "structures": loadout()})
    response = client.post("/api/v1/laydowns", json=good)
    assert response.status_code == 201
    path = f"/api/v1/laydowns/{response.json()['id']}"
    bad = copy.deepcopy(good)
    bad["spec"]["structures"][1]["mountSlot"] = "primary"
    assert client.put(path, json=bad).status_code == 422
    assert client.get(path).json()["spec"] == good["spec"]


def test_all_layout_ids_belong_to_the_strict_catalogue_and_every_slot_round_trips():
    shared = Path(__file__).resolve().parents[2] / "shared" / "vehicle-mounts.json"
    catalogue = json.loads(shared.read_text(encoding="utf-8"))
    assert set(catalogue["vehicles"]) == set(VehicleName.__args__)
    for vehicle, layout in catalogue["vehicles"].items():
        for slot in layout["slots"]:
            assert set(slot["allowed"]) <= set(SystemId.__args__)
            for system in slot["allowed"]:
                row = mounted(slot["id"], system, vehicle=vehicle)
                parsed = LaydownSpec.model_validate({**SPEC, "structures": [row]})
                assert parsed.model_dump()["structures"] == [row]


def test_new_commands_remain_bounded_json_and_round_trip_in_runs(client):
    mounts = [{"slot": "primary", "system": "jammer"}, {"slot": "sensor_front", "system": "rf_s"}]
    commands = [{"step": 0, "name": "placeVehicle", "args": ["hilux", 25, 25, mounts]},
                {"step": 0, "name": "configureVehicle", "args": ["carrier-1", mounts]}]
    response = client.post("/api/v1/runs", json=run(spec={**SPEC, "structures": loadout()}, commands=commands))
    assert response.status_code == 201, response.text
    assert response.json()["commands"] == commands

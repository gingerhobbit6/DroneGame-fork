"""Scenario airspace and expanded carriers survive the strict API boundary."""

import copy

import pytest
from conftest import SPEC, laydown, run
from pydantic import ValidationError

from app.schemas import VehicleName
from app.traffic_schemas import TrafficConfig


def route(**overrides):
    return {
        "id": "civil-east", "types": ["boeing747"], "ratePerHour": 2, "maxActive": 2,
        "altitudeM": 9500, "altitudeReference": "msl", "waypoints": [[-30_000, 5000], [30_000, 5000]],
        "closed": [[600, 1200]], "allegiance": "neutral", "mission": "civilian", "clearance": True,
        **overrides,
    }


def traffic(**overrides):
    return {
        "version": 1, "profile": "custom", "intensity": "sparse", "birds": True,
        "military": ["chinook", "a400m"], "exceptions": False, "routes": [route()], **overrides,
    }


@pytest.mark.parametrize("path,body", [("laydowns", laydown), ("runs", run)])
def test_custom_airspace_round_trips_with_laydown_and_run(client, path, body):
    config = traffic()
    sent = body(spec={**copy.deepcopy(SPEC), "traffic": config})
    response = client.post(f"/api/v1/{path}", json=sent)
    assert response.status_code == 201, response.text
    saved = client.get(f"/api/v1/{path}/{response.json()['id']}").json()
    assert saved["spec"]["traffic"] == config


@pytest.mark.parametrize("legacy", [None, "none", "birds", "busy"])
def test_legacy_saves_keep_their_traffic_intent(client, legacy):
    spec = copy.deepcopy(SPEC)
    if legacy is not None:
        spec["traffic"] = legacy
    response = client.post("/api/v1/laydowns", json=laydown(spec=spec))
    assert response.status_code == 201
    saved = response.json()["spec"]
    if legacy is None:
        assert "traffic" not in saved  # the game treats omission as Off
    else:
        assert saved["traffic"] == legacy


def test_empty_config_has_safe_off_defaults():
    assert TrafficConfig().model_dump() == {
        "version": 1, "profile": "off", "intensity": "sparse", "birds": False,
        "military": [], "exceptions": False, "routes": [],
    }


@pytest.mark.parametrize("overrides", [
    {"version": 2}, {"version": True}, {"profile": "battle"}, {"intensity": "enormous"},
    {"birds": "false"}, {"exceptions": 1}, {"military": ["boeing747"]},
    {"military": ["chinook", "chinook"]}, {"military": ["apache"] * 7},
    {"profile": "civilian"}, {"routes": [route()] * 9},
    {"routes": [route(), route()]}, {"url": "https://example.invalid/model.glb"},
])
def test_bad_airspace_is_refused_without_saving(client, overrides):
    response = client.post("/api/v1/laydowns", json=laydown(spec={**SPEC, "traffic": traffic(**overrides)}))
    assert response.status_code == 422
    assert client.get("/api/v1/laydowns").json() == []


@pytest.mark.parametrize("overrides", [
    {"id": "a" * 33}, {"id": "../model"}, {"types": []}, {"types": ["unknown"]},
    {"types": ["dauphin", "dauphin"]}, {"ratePerHour": 61}, {"ratePerHour": -1},
    {"ratePerHour": "2"}, {"maxActive": True}, {"maxActive": 0}, {"maxActive": 9},
    {"altitudeM": 19}, {"altitudeM": 14_001}, {"altitudeReference": "sea"},
    {"waypoints": [[0, 0]]}, {"waypoints": [[0, 0]] * 17},
    {"waypoints": [[100_001, 0], [0, 0]]}, {"waypoints": [[0, 0], [0, 0]]},
    {"waypoints": [[0, 0], [49, 0]]}, {"altitudeM": 5999}, {"altitudeReference": "agl"},
    {"closed": [[30, 20]]}, {"closed": [[20, 20]]}, {"closed": [[-1, 20]]},
    {"closed": [[1, 86_401]]}, {"closed": [[1, 2]] * 17},
    {"allegiance": "hostile"}, {"mission": "attack"}, {"clearance": "yes"},
    {"asset": "https://example.invalid/unsafe.glb"},
])
def test_bad_routes_are_refused(client, overrides):
    config = traffic(routes=[route(**overrides)])
    assert client.post("/api/v1/laydowns", json=laydown(spec={**SPEC, "traffic": config})).status_code == 422


def test_minimum_airliner_altitude_and_waypoint_spacing_are_accepted():
    config = traffic(routes=[route(altitudeM=6000, waypoints=[[0, 0], [50, 0]])])
    assert TrafficConfig.model_validate(config).routes[0].altitudeM == 6000


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), -float("inf")])
def test_nonfinite_route_values_are_refused(bad):
    for overrides in [{"ratePerHour": bad}, {"altitudeM": bad}, {"waypoints": [[bad, 0], [0, 1]]}]:
        with pytest.raises(ValidationError):
            TrafficConfig.model_validate(traffic(routes=[route(**overrides)]))


def test_all_ten_vehicle_types_round_trip_in_a_pack_and_a_laydown(client):
    ids = list(VehicleName.__args__)
    assert len(ids) == 10
    assets = {"systems": [], "vehicles": [{"id": id_, "count": 1} for id_ in ids], "people": []}
    made = client.post("/api/v1/units", json={"name": "Mixed transport", "echelon": "troop", "assets": assets})
    assert made.status_code == 201, made.text
    assert client.get(f"/api/v1/units/{made.json()['id']}").json()["assets"] == assets
    structures = [{**SPEC["structures"][0], "id": "rf", "vehicle": id_, "x": i * 5} for i, id_ in enumerate(ids)]
    saved = client.post("/api/v1/laydowns", json=laydown(spec={**SPEC, "structures": structures}))
    assert saved.status_code == 201, saved.text
    assert [s["vehicle"] for s in saved.json()["spec"]["structures"]] == ids


def test_a_pack_rejects_more_than_ten_vehicle_lines(client):
    vehicles = [{"id": "hilux", "count": 1}] * 11
    response = client.post("/api/v1/units", json={"name": "Too many", "echelon": "troop", "assets": {"vehicles": vehicles}})
    assert response.status_code == 422

"""Hand-held patrol settings stay bounded and survive the save boundary."""
import pytest
from conftest import SPEC, laydown
from pydantic import ValidationError

from app.schemas import Escort


def test_tuned_foot_equipment_round_trips(client):
    column = [{"vehicle": "foot", "system": "gun_shotgun", "soldier": 0, "gap": 0, "settings": [{"reload": 1.5}]}]
    made = client.post("/api/v1/laydowns", json=laydown(spec={**SPEC, "patrol": [[10, 10], [30, 10]], "patrolColumn": column}))
    assert made.status_code == 201, made.text
    assert client.get(f"/api/v1/laydowns/{made.json()['id']}").json()["spec"]["patrolColumn"] == column


@pytest.mark.parametrize("row", [
    {"vehicle": "hilux", "system": "rf_s", "settings": [{}]},
    {"vehicle": "foot", "system": "gun_shotgun", "also": ["rf_rfpatrol"], "settings": [{}]},
    {"vehicle": "foot", "system": "gun_shotgun", "settings": [{}, {}, {}]},
    {"vehicle": "foot", "system": "gun_shotgun", "settings": ["untrusted"]},
])
def test_foot_settings_must_match_bounded_equipment(row):
    with pytest.raises(ValidationError):
        Escort.model_validate({"gap": 0, **row})

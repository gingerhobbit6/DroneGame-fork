"""Validate saved carrier relationships against the shared, trusted game layout."""

import json
import math
from pathlib import Path


# Fixed repository data, never a filename or URL supplied in a saved deployment.
CATALOGUE_PATH = Path(__file__).resolve().parents[2] / "shared" / "vehicle-mounts.json"
VEHICLE_LAYOUTS = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))["vehicles"]
MAX_VEHICLE_MOUNTS = 4


def carrier_identifier(value: str) -> str:
    if value.lower() in {"constructor", "prototype", "__proto__"}:
        raise ValueError("reserved carrier identifier")
    return value


def validate_panel_value(settings):
    """Check raw values before Pydantic can coerce booleans into numbers."""
    if isinstance(settings, dict) and "panels" in settings:
        count = settings["panels"]
        if (isinstance(count, bool) or not isinstance(count, (int, float))
                or not math.isfinite(count) or count != int(count) or not 1 <= count <= 4):
            raise ValueError("panel count must be a whole number from 1 to 4")
    return settings


def validate_loadout(vehicle: str, mounts: list[dict]) -> None:
    profile = VEHICLE_LAYOUTS.get("themis" if vehicle == "mule" else vehicle)
    if profile is None:
        raise ValueError("unknown carrier type")
    slots = {slot["id"]: slot for slot in profile["slots"]}
    if not 1 <= len(mounts) <= len(slots):
        raise ValueError("loadout exceeds the carrier's mounting positions")
    occupied = set()
    for mount in mounts:
        slot = slots.get(mount["slot"])
        if slot is None:
            raise ValueError("unknown mounting position for this carrier")
        if mount["slot"] in occupied:
            raise ValueError("a mounting position can contain only one device")
        if mount["system"] not in slot["allowed"]:
            raise ValueError("equipment is incompatible with this mounting position")
        settings = validate_panel_value(mount.get("settings"))
        if settings and settings.get("panels", 1) > slot["maxPanels"]:
            raise ValueError("too many radar panels for this mounting position")
        occupied.add(mount["slot"])
    for mount in mounts:
        # These measured swept footprints originate at the primary position.
        # A compact copy fitted elsewhere does not reserve the primary's space.
        if mount["slot"] != "primary":
            continue
        reserved = set(profile["reservations"].get(mount["system"], ()))
        if (reserved - {mount["slot"]}) & occupied:
            raise ValueError("large equipment reserves nearby mounting positions")


def validate_legacy_fit(vehicle: str, system: str) -> None:
    """Old one-system vehicles keep their shape and an independent identity."""
    profile = VEHICLE_LAYOUTS.get("themis" if vehicle == "mule" else vehicle)
    if profile is None or not any(system in slot["allowed"] for slot in profile["slots"]):
        raise ValueError("equipment cannot be carried by this vehicle")


def legacy_mounts(vehicle: str, systems: list[str]) -> list[dict]:
    """Allocate older unnamed devices to legal distinct positions."""
    profile = VEHICLE_LAYOUTS.get("themis" if vehicle == "mule" else vehicle)
    if profile is None or not 1 <= len(systems) <= MAX_VEHICLE_MOUNTS:
        raise ValueError("invalid legacy carrier loadout")

    def fit(index, mounts):
        if index == len(systems):
            return mounts
        for slot in profile["slots"]:
            trial = [*mounts, {"slot": slot["id"], "system": systems[index]}]
            try:
                validate_loadout(vehicle, trial)
            except ValueError:
                continue
            found = fit(index + 1, trial)
            if found is not None:
                return found
        return None

    result = fit(0, [])
    if result is None:
        raise ValueError("legacy equipment does not fit the carrier's positions")
    return result


def validate_carrier_groups(records: list[dict]) -> None:
    groups = {}
    for record in records:
        carrier = record.get("carrierId")
        if carrier is None:
            continue
        identity = (record["vehicle"], record["x"], record["z"])
        group = groups.setdefault(carrier, {"identity": identity, "mounts": []})
        if group["identity"] != identity:
            raise ValueError("shared carrier records must have the same vehicle and position")
        group["mounts"].append({"slot": record["mountSlot"], "system": record["id"],
                                "settings": record.get("settings")})
    for group in groups.values():
        validate_loadout(group["identity"][0], group["mounts"])

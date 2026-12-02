"""What the API accepts and returns. This is the trust boundary: everything is checked here, and unknown fields are refused."""

import re
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict, Field, JsonValue, StringConstraints, field_validator, model_validator

from app.traffic_schemas import SavedTraffic
from app.vehicle_mounts import MAX_VEHICLE_MOUNTS, carrier_identifier, legacy_mounts, validate_carrier_groups, validate_legacy_fit, validate_loadout, validate_panel_value

# Names the game uses. A test compares these with the frontend's config, so they cannot drift apart.
SystemId = Literal[
    "radar", "radar_s", "radar_a400", "radar_a800", "radar_giraffe", "radar_l", "rf", "rf_s", "rf_elysion", "rf_airfence", "rf_l", "camera", "camera_s", "camera_l", "acoustic", "acoustic_s", "acoustic_l",
    "jammer", "jammer_s", "jammer_l", "jammer_auds", "jammer_neo", "jammer_jupiter", "jammer_sf", "jammer_mk4", "jammer_skywiper", "jammer_kvertus", "jammer_dgmk3", "jammer_dgtac", "interceptor", "interceptor_s", "interceptor_l", "interceptor_p1",
    "missile", "missile_s", "missile_l", "missile_rr", "missile_hvm", "missile_paladin", "missile_skysabre", "gun_hmg", "gun_s", "gun_50", "gun_l", "gun_skyranger", "gun_gepard",
    "gun_shotgun", "gun_droneround", "rf_rfpatrol", "rf_chuyka", "camera_podview", "camera_spyke", "camera_skyspyke", "radar_xenta", "radar_echoshield", "jammer_vepr",
    "laser", "laser_s", "laser_l", "laser_rfdew",
]
Uplink = Literal["starlink", "cellular"]
CellBand = Literal["B8", "B3", "n78"]
JamBand = Literal["control900", "control24", "video58", "gnss"]
# A drone type the waves may send. The game keeps only the ids it knows, so this checks the shape alone.
DroneTypeId = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9_]{0,31}$")]
MAX_ATTACK_TYPES = 64
MAX_PER_TYPE = 30  # of one drone type in a wave: MAX_PER_TYPE in frontend/src/sim/attack-mix.js
Protection = Literal["open", "building", "bunker"]
VehicleName = Literal["patria", "hilux", "themis", "boxer", "mansv", "landrover", "jackal", "foxhound", "van", "lorry"]  # PATROL_VEHICLES in frontend/src/sim/config/patrol.js
_renamed = BeforeValidator(lambda v: {"mule": "themis"}.get(v, v) if isinstance(v, str) else v)
PatrolVehicle = Annotated[VehicleName, _renamed]
EscortCarrier = Annotated[Literal["patria", "hilux", "themis", "boxer", "mansv", "landrover", "jackal", "foxhound", "van", "lorry", "foot"], _renamed]
MAX_ESCORTS = 6
LEGACY_PATROL_DEVICE_COUNT = 2  # PATROL.foot.column; parity-checked in test_vehicle_mounts.py
MAX_ESCORT_GAP = 200  # metres along the route, ahead of the people or (negative) behind
MAX_ESCORT_SIDE = 100  # metres to the right of the people or (negative) to the left
MAX_FOOT_BEARERS = 24  # soldiers carrying systems in a column (MAX_FOOT_BEARERS in frontend/src/sim/config/patrol.js)
PatrolType = Literal["dismounted", "mounted", "mixed"]  # PATROL_TYPES in frontend/src/sim/config/patrol.js
PATROL_SPACING = {"dismounted": (2, 30), "mounted": (10, 80), "mixed": (2, 30)}  # metres between members: `spacing` in PATROL_TYPES
PATROL_WIDTH = (20, 1000)  # metres: CORRIDOR in frontend/src/sim/route.js
Formation = Literal["file", "staggered", "wedge"]  # FORMATIONS in frontend/src/sim/formation.js

WORLD_LIMIT = 1350  # scene units: the ground reaches 27 km from the site (WORLD.radius), at 20 m a unit
MAX_SYSTEMS = 200
MAX_COMMANDS = 20_000
MAX_UNIT_SETTINGS = 16
MAX_FIGURES_PER_ITEM = 40
MAX_ZONE_POINTS = 32
MAX_PEOPLE_GROUPS = 50
MAX_PEOPLE_PER_GROUP = 500

_CONTROL_CHARACTERS = re.compile(r"[\x00-\x1f\x7f]")


def _no_control_characters(text: str) -> str:
    if _CONTROL_CHARACTERS.search(text):
        raise ValueError("must not contain control characters")
    return text


Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100), AfterValidator(_no_control_characters)]
Seed = Annotated[str, StringConstraints(min_length=1, max_length=64), AfterValidator(_no_control_characters)]
GameVersion = Annotated[str, StringConstraints(pattern=r"^[0-9A-Za-z.+-]{1,32}$")]
Coordinate = Annotated[float, Field(ge=-WORLD_LIMIT, le=WORLD_LIMIT)]
Count = Annotated[int, Field(ge=0, le=1_000_000_000)]
Money = Annotated[float, Field(ge=-1e10, le=1e10)]


FigureKey = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_]{1,32}$")]
Figure = Annotated[float, Field(ge=0, le=1e12)]
SettingChoice = Annotated[str, StringConstraints(pattern=r"^[a-z]{1,16}$")]
SettingNumber = Annotated[float, Field(ge=-150, le=1e12)]  # a radar beam's low edge sits below the horizon, and a receiver's sensitivity is in dBm
Bearing = Annotated[int, Field(ge=0, lt=360)]
SettingArcs = Annotated[list[Annotated[list[Bearing], Field(min_length=2, max_length=2)]], Field(max_length=3)]  # blanking arcs, [from, to]
SettingBands = Annotated[list[JamBand], Field(min_length=1, max_length=4)]  # the bands a jammer is fitted for
UnitName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40), AfterValidator(_no_control_characters)]
Callsign = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9 -]{0,11}$")]
CarrierId = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$"), AfterValidator(carrier_identifier)]
MountSlot = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9_]{0,31}$")]
UnitSettings = Annotated[dict[FigureKey, SettingNumber | SettingChoice | SettingArcs | SettingBands], Field(max_length=MAX_UNIT_SETTINGS)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class PlacedSystem(Strict):
    id: SystemId
    x: Coordinate
    z: Coordinate
    uplink: Uplink | None
    cellBand: CellBand
    jam: list[JamBand] | None = Field(max_length=4)
    on: Literal[True] | None = Field(default=None, exclude_if=lambda v: v is None)  # a jammer switched on by hand
    # Shape and coarse bounds only: class limits belong to the game, which clamps to them when it loads a laydown.
    settings: dict[FigureKey, SettingNumber | SettingChoice | SettingArcs | SettingBands] | None = Field(default=None, max_length=MAX_UNIT_SETTINGS, exclude_if=lambda v: v is None)
    name: UnitName | None = Field(default=None, exclude_if=lambda v: v is None)
    callsign: Callsign | None = Field(default=None, exclude_if=lambda v: v is None)
    vehicle: PatrolVehicle | None = Field(default=None, exclude_if=lambda v: v is None)  # parked on one from a deployment pack
    carrierId: CarrierId | None = Field(default=None, exclude_if=lambda v: v is None)
    mountSlot: MountSlot | None = Field(default=None, exclude_if=lambda v: v is None)
    rider: Literal[True] | None = Field(default=None, exclude_if=lambda v: v is None)  # older multi-device carrier saves

    @model_validator(mode="before")
    @classmethod
    def raw_mount_settings(cls, value):
        if isinstance(value, dict) and (value.get("carrierId") is not None or value.get("mountSlot") is not None):
            validate_panel_value(value.get("settings"))
        return value

    @model_validator(mode="after")
    def mounted_identity(self):
        if self.carrierId is not None or self.mountSlot is not None:
            if self.vehicle is None or self.carrierId is None or self.mountSlot is None:
                raise ValueError("grouped equipment requires vehicle, carrierId and mountSlot")
            validate_loadout(self.vehicle, [{"slot": self.mountSlot, "system": self.id, "settings": self.settings}])
        elif self.vehicle is not None:
            validate_legacy_fit(self.vehicle, self.id)
        return self


class PlacedPeople(Strict):
    x: Coordinate
    z: Coordinate
    count: Annotated[int, Field(ge=1, le=MAX_PEOPLE_PER_GROUP)]
    protection: Protection
    # soldiers are drawn in uniform; a group without it is civilians, as every group saved before it was
    role: Literal["military"] | None = Field(default=None, exclude_if=lambda role: role is None)


class MountedEquipment(Strict):
    slot: MountSlot
    system: SystemId
    settings: UnitSettings | None = Field(default=None, exclude_if=lambda v: v is None)

    @field_validator("settings", mode="before")
    @classmethod
    def raw_mount_settings(cls, value):
        return validate_panel_value(value)


class Escort(Strict):
    """One carrier and its fitted devices, retaining older one-system columns."""

    vehicle: EscortCarrier
    system: SystemId | None = Field(default=None, exclude_if=lambda v: v is None)
    mounts: list[MountedEquipment] | None = Field(default=None, min_length=1, max_length=MAX_VEHICLE_MOUNTS, exclude_if=lambda v: v is None)
    also: list[SystemId] | None = Field(default=None, min_length=1, max_length=MAX_VEHICLE_MOUNTS - 1, exclude_if=lambda v: v is None)
    settings: list[UnitSettings] | None = Field(default=None, min_length=1, max_length=2, exclude_if=lambda v: v is None)
    gap: Annotated[float, Field(ge=-MAX_ESCORT_GAP, le=MAX_ESCORT_GAP)]
    side: Annotated[float, Field(ge=-MAX_ESCORT_SIDE, le=MAX_ESCORT_SIDE)] | None = Field(default=None, exclude_if=lambda side: side is None)  # older columns have none
    soldier: Annotated[int, Field(ge=0, le=99)] | None = Field(default=None, exclude_if=lambda soldier: soldier is None)  # a soldier on foot: their place in the formation

    @model_validator(mode="after")
    def fitted_loadout(self):
        if (self.system is None) == (self.mounts is None) or self.mounts is not None and self.also is not None:
            raise ValueError("choose either legacy systems or a mounting loadout")
        if self.settings is not None and (self.vehicle != "foot" or len(self.settings) != 1 + len(self.also or [])):
            raise ValueError("settings must match the soldier's hand-held systems")
        if self.vehicle == "foot":
            takes = {"rf_rfpatrol", "rf_chuyka", "gun_shotgun", "gun_droneround"}
            if self.mounts is not None or len(self.also or []) > 1 or not {self.system, *(self.also or [])} <= takes:
                raise ValueError("a soldier carries at most two compatible hand-held systems")
        elif self.mounts is None:
            legacy_mounts(self.vehicle, [self.system, *(self.also or [])])
        else:
            validate_loadout(self.vehicle, [mount.model_dump() for mount in self.mounts])
        if self.vehicle != "foot" and self.soldier is not None:
            raise ValueError("only a soldier on foot has a formation place")
        return self


def _column_sizes(column: list[Escort] | None) -> list[Escort] | None:
    """Up to MAX_ESCORTS vehicles and MAX_FOOT_BEARERS soldiers carrying systems, as columnProblem in frontend/src/sim/patrol.js."""
    if column is not None:
        foot = sum(e.vehicle == "foot" for e in column)
        placed = [e.soldier for e in column if e.vehicle == "foot" and e.soldier is not None]
        if len(set(placed)) < len(placed):
            raise ValueError("each soldier has one place in the column")
        if len(column) - foot > MAX_ESCORTS:
            raise ValueError(f"a patrol takes {MAX_ESCORTS} vehicles at most")
        if foot > MAX_FOOT_BEARERS:
            raise ValueError(f"{MAX_FOOT_BEARERS} soldiers at most can carry systems")
    return column

class PatrolPlan(Strict):
    """How wide a patrol's corridor is, and the formation its soldiers walk in."""

    width: Annotated[float, Field(ge=PATROL_WIDTH[0], le=PATROL_WIDTH[1])]
    formation: Formation
    type: PatrolType | None = Field(default=None, exclude_if=lambda t: t is None)  # older plans have none, and are mixed
    spacing: Annotated[float, Field(ge=2, le=150)] | None = Field(default=None, exclude_if=lambda spacing: spacing is None)  # metres between members

    @model_validator(mode="after")
    def spacing_suits_the_type(self) -> "PatrolPlan":
        low, high = PATROL_SPACING[self.type or "mixed"]
        if self.spacing is not None and not low <= self.spacing <= high:
            raise ValueError(f"a {self.type or 'mixed'} patrol's spacing is {low} to {high} m")
        return self


class LaydownSpec(Strict):
    """The shape of captureLaydown() in frontend/src/sim/laydown.js, including the area to defend, which the enemy attacks."""

    structures: list[PlacedSystem] = Field(max_length=MAX_SYSTEMS)
    fusionUplinks: list[Uplink] = Field(max_length=2)
    fusionCell: CellBand
    attack: list[DroneTypeId] | None = Field(default=None, min_length=1, max_length=MAX_ATTACK_TYPES, exclude_if=lambda attack: attack is None)
    # exact numbers of each drone for every wave; without it the waves keep their own sizes
    attackCounts: dict[DroneTypeId, Annotated[int, Field(ge=1, le=MAX_PER_TYPE, strict=True)]] | None = Field(default=None, min_length=1, max_length=MAX_ATTACK_TYPES, exclude_if=lambda counts: counts is None)
    # how well each drone type is flown, for those not left at trained
    attackSkill: dict[DroneTypeId, Literal["novice", "expert"]] | None = Field(default=None, min_length=1, max_length=MAX_ATTACK_TYPES, exclude_if=lambda skill: skill is None)
    conditions: Literal["day", "dusk", "night", "rain"] | None = Field(default=None, exclude_if=lambda conditions: conditions is None)  # light and weather
    traffic: SavedTraffic | None = Field(default=None, exclude_if=lambda traffic: traffic is None)  # missing legacy settings mean Off
    people: list[PlacedPeople] | None = Field(default=None, max_length=MAX_PEOPLE_GROUPS, exclude_if=lambda people: people is None)
    zone: list[Annotated[list[Coordinate], Field(min_length=2, max_length=2)]] | None = Field(default=None, min_length=3, max_length=MAX_ZONE_POINTS, exclude_if=lambda zone: zone is None)
    # a patrol's route from its start to its end (see docs/PATROL_MODE.md); the game checks it again on the ground when it is restored
    patrol: list[Annotated[list[Coordinate], Field(min_length=2, max_length=2)]] | None = Field(default=None, min_length=2, max_length=MAX_ZONE_POINTS, exclude_if=lambda patrol: patrol is None)
    # the vehicles that escort it; a patrol saved before there was a choice gets the default column
    patrolColumn: Annotated[list[Escort] | None, AfterValidator(_column_sizes)] = Field(default=None, min_length=0, max_length=MAX_ESCORTS + MAX_FOOT_BEARERS, exclude_if=lambda column: column is None)
    # its corridor and formation; a patrol saved before there was a choice gets the default plan
    patrolPlan: PatrolPlan | None = Field(default=None, exclude_if=lambda plan: plan is None)
    # rules of engagement: for a weapon, the drone types it must not fire at ("unknown" is a track no sensor has named). cleanRules in engage-rules.js
    engageRules: dict[SystemId, Annotated[list[DroneTypeId], Field(min_length=1, max_length=MAX_ATTACK_TYPES + 1)]] | None = Field(default=None, max_length=MAX_SYSTEMS, exclude_if=lambda rules: rules is None)

    @model_validator(mode="after")
    def consistent_mounts(self):
        validate_carrier_groups([system.model_dump() for system in self.structures])
        escort_devices = 0
        if self.patrol is not None:
            # A route saved before configurable columns activates the default
            # escort. Column metadata without a route does not deploy anything.
            escort_devices = LEGACY_PATROL_DEVICE_COUNT if self.patrolColumn is None else sum(
                len(row.mounts) if row.mounts is not None else 1 + len(row.also or []) for row in self.patrolColumn)
        if len(self.structures) + escort_devices > MAX_SYSTEMS:
            raise ValueError("parked and patrol equipment exceeds the system limit")
        return self


FigureGroup = Annotated[dict[FigureKey, Annotated[dict[FigureKey, Figure], Field(max_length=MAX_FIGURES_PER_ITEM)]], Field(max_length=MAX_FIGURES_PER_ITEM)]


class Figures(Strict):
    """The shape of exportFigures() in frontend/src/sim/config/figures.js: only the figures that differ from the researched ones."""

    structures: FigureGroup = {}
    drones: FigureGroup = {}
    comms: FigureGroup = {}
    people: FigureGroup = Field(default={}, exclude_if=lambda people: not people)  # left out until someone edits one, as older records have none
    patrol: FigureGroup = Field(default={}, exclude_if=lambda patrol: not patrol)
    world: Annotated[dict[FigureKey, Figure], Field(max_length=4)] = {}
    waves: Annotated[dict[FigureKey, Figure], Field(max_length=4)] = {}
    adapt: Annotated[dict[FigureKey, Figure], Field(max_length=4)] = {}


class Command(Strict):
    step: Count
    name: Annotated[str, StringConstraints(pattern=r"^[A-Za-z]{1,40}$")]
    args: list[JsonValue] = Field(max_length=8)


class LaydownIn(Strict):
    name: Name
    world: Seed
    spec: LaydownSpec
    game_version: GameVersion


class LaydownSummary(BaseModel):
    id: int
    name: str
    world: str
    game_version: str
    created_at: str
    updated_at: str


class LaydownOut(LaydownSummary):
    spec: LaydownSpec


class RunIn(Strict):
    scenario_seed: Seed
    world: Seed
    spec: LaydownSpec
    figures: Figures
    commands: list[Command] = Field(max_length=MAX_COMMANDS)
    game_version: GameVersion
    digest: Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{1,16}$")]
    waves_completed: Count
    kills: Count
    leaks: Count
    health: Annotated[float, Field(ge=0, le=100)]
    budget_left: Money
    capex: Money
    consumables: Money
    enemy_cost: Money


class RunSummary(BaseModel):
    id: int
    scenario_seed: str
    world: str
    game_version: str
    digest: str
    waves_completed: int
    kills: int
    leaks: int
    health: float
    budget_left: float
    capex: float
    consumables: float
    enemy_cost: float
    finished_at: str


class RunOut(RunSummary):
    spec: LaydownSpec
    figures: Figures
    commands: list[Command]


class RunPage(BaseModel):
    items: list[RunSummary]
    total: int


class FigureSetIn(Strict):
    name: Name
    figures: Figures
    game_version: GameVersion


class FigureSetSummary(BaseModel):
    id: int
    name: str
    game_version: str
    created_at: str


class FigureSetOut(FigureSetSummary):
    figures: Figures

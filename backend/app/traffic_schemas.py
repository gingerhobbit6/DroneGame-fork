"""Bounded airspace configuration saved with a scenario, never arbitrary asset URLs."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator, model_validator

TrafficAircraft = Literal["bird", "apache", "dauphin", "chinook", "merlin", "a400m", "typhoon", "boeing747"]
MilitaryAircraft = Literal["apache", "dauphin", "chinook", "merlin", "a400m", "typhoon"]
TrafficProfile = Literal["off", "civilian", "grey-zone", "wartime", "custom"]
TrafficIntensity = Literal["sparse", "typical", "busy"]
RouteId = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_-]{1,32}$")]
Metres = Annotated[float, Field(strict=True, ge=-100_000, le=100_000)]
Seconds = Annotated[float, Field(strict=True, ge=0, le=86_400)]
Waypoint = Annotated[list[Metres], Field(min_length=2, max_length=2)]
Closure = Annotated[list[Seconds], Field(min_length=2, max_length=2)]


class TrafficStrict(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class TrafficRoute(TrafficStrict):
    """Coordinates are east/north metres; closure times are scenario seconds."""

    id: RouteId
    types: list[TrafficAircraft] = Field(min_length=1, max_length=8)
    ratePerHour: Annotated[float, Field(strict=True, ge=0, le=60)]
    maxActive: Annotated[int, Field(strict=True, ge=1, le=8)]
    altitudeM: Annotated[float, Field(strict=True, ge=20, le=14_000)]
    altitudeReference: Literal["agl", "msl"]
    waypoints: list[Waypoint] = Field(min_length=2, max_length=16)
    closed: list[Closure] = Field(default_factory=list, max_length=16)
    allegiance: Literal["neutral", "friendly"]
    mission: Literal["civilian", "military", "emergency", "bird"]
    clearance: Annotated[bool, Field(strict=True)] = False

    @field_validator("types")
    @classmethod
    def unique_types(cls, values):
        if len(values) != len(set(values)):
            raise ValueError("list each aircraft type once")
        return values

    @field_validator("closed")
    @classmethod
    def forward_closures(cls, values):
        if any(end <= start for start, end in values):
            raise ValueError("each closure must end after it starts")
        return values

    @field_validator("waypoints")
    @classmethod
    def separated_waypoints(cls, values):
        if any((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 < 50**2 for a, b in zip(values, values[1:])):
            raise ValueError("successive waypoints must be at least 50 metres apart")
        return values

    @model_validator(mode="after")
    def airliner_altitude(self):
        if "boeing747" in self.types and (self.altitudeReference != "msl" or self.altitudeM < 6000):
            raise ValueError("airliner routes require at least 6000 metres MSL")
        return self


class TrafficConfig(TrafficStrict):
    version: Annotated[int, Field(strict=True, ge=1, le=1)] = 1
    profile: TrafficProfile = "off"
    intensity: TrafficIntensity = "sparse"
    birds: Annotated[bool, Field(strict=True)] = False
    military: list[MilitaryAircraft] = Field(default_factory=list, max_length=6)
    exceptions: Annotated[bool, Field(strict=True)] = False
    routes: list[TrafficRoute] = Field(default_factory=list, max_length=8)

    @field_validator("military")
    @classmethod
    def unique_military(cls, values):
        if len(values) != len(set(values)):
            raise ValueError("list each military aircraft type once")
        return values

    @model_validator(mode="after")
    def route_contract(self):
        if self.routes and self.profile != "custom":
            raise ValueError("authored routes require the custom profile")
        if len({route.id for route in self.routes}) != len(self.routes):
            raise ValueError("route IDs must be unique")
        return self


# Older fork scenarios retain their exact saved value; the game migrates it on load.
SavedTraffic = TrafficConfig | Literal["none", "birds", "busy"]

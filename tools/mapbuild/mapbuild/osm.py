"""OpenStreetMap buildings and building parts: the buildings people know inside OS OpenMap Local's blocks, with their own heights,
pointed roofs and the names of notable ones.

OpenStreetMap is © OpenStreetMap contributors under the Open Database Licence 1.0. A pack made with it carries CREDIT, and its
buildings are a Produced Work of the database: anyone given the pack may ask for them under the same licence (docs/MAPS.md).

Read with GDAL's OSM driver from a Geofabrik extract (.osm.pbf), or from a small .osm file in the tests."""

import os
import re

import numpy as np
import shapely
from pyogrio.raw import read as ogr_read
from shapely import STRtree

from . import fit
from .features import MAX_NAMES, to_scene
from .grid import Window

CREDIT = "Buildings and landmark names © OpenStreetMap contributors, under the Open Database Licence 1.0"
CONFIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "osmconf.ini")
FIELDS = ["name", "building", "building_part", "height", "min_height", "building_levels", "building_min_level", "roof_shape", "roof_height", "wikidata", "wikipedia"]
MAX_OSM_BYTES = 2_500_000_000  # England's extract is about 1.5 GB, Greater London's 130 MB
MAX_OSM_FEATURES = 3_000_000  # Greater London has about 1.4 million buildings and parts
MAX_TAG_M = 1000.0  # MAX_SIDE in frontend/src/sim/world-pack.js: no building is taller
LEVEL_M = 3.0  # metres a storey, where OpenStreetMap gives storeys and no height
POINTED = ("pyramidal", "dome", "onion", "cone")  # roofs drawn rising to a point; every other shape is drawn flat
COVERED = 0.5  # an OS block at least this much under OpenStreetMap buildings gives way to them
MIN_AREA = 2.0  # square metres: smaller pieces are mapping slips
LANDMARK = "Landmark"  # the kind of a name row that labels a building: map-texture.js leaves it off the ground picture
NUMBER = re.compile(r"\s*(\d+(?:\.\d+)?)\s*(?:m|metres|meters)?\s*")


def metres(values) -> np.ndarray:
    """A tag's metres, or NaN where it is missing or not plain metres ("300'" is feet, so it is left out)."""
    out = np.full(len(values), np.nan)
    for n, value in enumerate(values):
        if value and (match := NUMBER.fullmatch(str(value))) and float(match.group(1)) <= MAX_TAG_M:
            out[n] = float(match.group(1))
    return out


def _check_file(path: str) -> None:
    """Only hand GDAL an actual OpenStreetMap file of a sane size, so a renamed file of another kind cannot choose its driver."""
    if os.path.getsize(path) > MAX_OSM_BYTES:
        raise SystemExit("refusing an OpenStreetMap file larger than any extract a pack needs")
    with open(path, "rb") as file:
        head = file.read(1024)
    name = path.lower()
    if not ((name.endswith(".osm.pbf") and b"OSMHeader" in head[:64]) or (name.endswith(".osm") and b"<osm" in head)):
        raise SystemExit("refusing a file that is not OpenStreetMap data")


def transformers():
    """The national grid to degrees and back with OSTN15: PROJ's plainer methods put OpenStreetMap metres away from the OS outlines."""
    return fit.best_transformer("EPSG:27700", "EPSG:4326"), fit.best_transformer("EPSG:4326", "EPSG:27700")


def read(path: str, window: Window) -> dict:
    """Every building and building part in the window, a polygon each on the national grid, with arrays in the same order:
    part (a building:part), height, base and roof in metres (NaN height where OpenStreetMap has none), name, notable (on Wikidata
    or Wikipedia) and source (the OpenStreetMap feature it came from: a building in several pieces gives several polygons)."""
    _check_file(path)
    to_degrees, to_grid = transformers()
    lon, lat = to_degrees.transform([window.west, window.right, window.west, window.right], [window.south, window.south, window.top, window.top])
    meta, _, geometry, data = ogr_read(path, layer="multipolygons", columns=FIELDS, bbox=(min(lon), min(lat), max(lon), max(lat)), force_2d=True,
                                       where="building IS NOT NULL OR building_part IS NOT NULL", max_features=MAX_OSM_FEATURES + 1, CONFIG_FILE=CONFIG)
    if len(geometry) > MAX_OSM_FEATURES:
        raise SystemExit("refusing an OpenStreetMap area with more buildings than a pack can use")
    tags = {field: np.asarray(column, dtype=object) for field, column in zip(meta["fields"], data)}
    shapes = shapely.transform(shapely.from_wkb(geometry), lambda xy: np.column_stack(to_grid.transform(xy[:, 0], xy[:, 1])))
    pieces, source = shapely.get_parts(shapes, return_index=True)
    fit = (shapely.get_type_id(pieces) == 3) & shapely.is_valid(pieces) & (shapely.area(pieces) >= MIN_AREA)
    pieces, source = pieces[fit], source[fit]
    tag = lambda field: tags[field][source]
    has = lambda field: np.array([bool(value) for value in tag(field)], bool)
    height = metres(tag("height"))
    height = np.where(np.isnan(height), metres(tag("building_levels")) * LEVEL_M, height)
    base = metres(tag("min_height"))
    base = np.nan_to_num(np.where(np.isnan(base), metres(tag("building_min_level")) * LEVEL_M, base))
    pointed = np.isin(tag("roof_shape").astype(str), POINTED)
    roof = metres(tag("roof_height"))
    roof = np.where(pointed, np.where(np.isnan(roof), np.sqrt(shapely.area(pieces)) / 2, roof), 0.0)  # untagged: as tall as half its width
    return {"shapes": pieces, "part": has("building_part"), "height": height, "base": base, "roof": roof,
            "name": np.array([str(n or "")[:80] for n in tag("name")], dtype=object), "notable": has("wikidata") | has("wikipedia"), "source": source}


def merge(houses, osm: dict, house_heights: np.ndarray | None = None) -> dict:
    """The buildings to draw: OpenStreetMap's where it maps them, and OS OpenMap Local's blocks where it does not.

    A building drawn by its parts gives way to them, as in OpenStreetMap's own 3D renderers. An OS block gives way where OpenStreetMap
    buildings cover at least COVERED of it. Returns shapes, and heights (house_heights for an OS block, a tag for OpenStreetMap, NaN
    for the pack's own heights to decide), base and roof, all in the same order."""
    houses = np.array(houses, dtype=object)  # a copy: invalid blocks are mended below, and the caller's stay as read
    shapes, part = osm["shapes"], osm["part"]
    whole = np.flatnonzero(~part)
    drawn = np.ones(len(shapes), bool)
    if len(whole) and part.any():
        inside = STRtree(shapes[whole]).query(shapely.point_on_surface(shapes[part]), predicate="within")
        drawn[whole[np.unique(inside[1])]] = False
    covered = np.zeros(len(houses))
    if len(houses) and len(whole):
        bad = ~shapely.is_valid(houses)
        houses[bad] = shapely.make_valid(houses[bad])
        house, building = STRtree(shapes[whole]).query(houses, predicate="intersects")
        shared = shapely.area(shapely.intersection(houses[house], shapes[whole][building]))
        covered = np.bincount(house, shared, minlength=len(houses)) / np.maximum(shapely.area(houses), 1e-9)
    kept = covered < COVERED
    own = np.full(len(houses), np.nan) if house_heights is None else np.asarray(house_heights, dtype="float64")
    return {"shapes": np.concatenate([houses[kept], shapes[drawn]]), "heights": np.concatenate([own[kept], osm["height"][drawn]]),
            "base": np.concatenate([np.zeros(kept.sum()), osm["base"][drawn]]), "roof": np.concatenate([np.zeros(kept.sum()), osm["roof"][drawn]]),
            "replaced": int((~kept).sum())}


def buildings(path: str, window: Window, houses, house_heights, room: int, say) -> dict:
    """merge's buildings from the OpenStreetMap file at `path`, with "landmarks", at most `room` name rows."""
    found = read(path, window)
    merged = merge(houses, found, house_heights)
    marks = landmarks(window, found, room)
    say(f"OpenStreetMap: {len(found['shapes'])} buildings and parts, {merged['replaced']} OS blocks give way to them, {len(marks)} landmarks named")
    return {**merged, "landmarks": marks}


def landmarks(window: Window, osm: dict, room: int) -> list[list]:
    """Name rows for notable buildings and parts, the largest piece of each, nearest the middle first, at most `room` of them."""
    room = max(0, min(room, MAX_NAMES))
    named = np.flatnonzero(osm["notable"] & (osm["name"] != ""))
    if not len(named) or not room:
        return []
    named = named[np.argsort(-shapely.area(osm["shapes"][named]), kind="stable")]
    named = named[np.unique(osm["source"][named], return_index=True)[1]]  # the first of each feature is its largest piece
    points = shapely.point_on_surface(osm["shapes"][named])
    rows = [[osm["name"][n], LANDMARK, "", *to_scene(window, p.x, p.y)] for n, p in zip(named, points)]
    return sorted(rows, key=lambda r: r[3] ** 2 + r[4] ** 2)[:room]

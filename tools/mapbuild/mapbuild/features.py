"""OS OpenMap Local: what covers the ground, and the buildings, power lines, roads and names drawn on it."""

import math
import os
import re
import zipfile
from glob import glob

import numpy as np
import shapely
from rasterio.features import rasterize
from rasterio.transform import from_origin
from shapely.geometry import mapping

from . import roofs
from .grid import CELL, Window
from .source_limits import read_shapefile, safe_archive_members

PYLON_SPACING = 260  # TERRAIN.pylonSpacing in the game
CORRIDOR_M = 50
MAX_BUILDINGS = 500_000  # MAX_BUILDINGS in frontend/src/sim/world-pack.js: the game refuses a pack with more
MAX_LINE_POINTS = 30_000  # includes every line in the pack, before the game builds wire meshes
MAX_LINES = 3_000
MAX_POWER_VERTICES = 100_000
MAX_ROAD_VERTICES = 2_000_000
MAX_ROAD_POINTS = 400_000  # MAX_ROAD_POINTS in frontend/src/sim/world-pack.js
MAX_ROADS = 150_000  # MAX_ROADS there too
MAX_SOURCE_ROADS = 1_000_000  # the 70 km round London has 316,290
MAX_NAMES = 25_000
MAX_SOURCE_OFFSET = 2_000_000  # a source feature may cross the window, but not the entire planet


def _check_shapes(window: Window, shapes, *, max_shapes: int, max_vertices: int, description: str) -> None:
    if len(shapes) > max_shapes or int(shapely.get_num_coordinates(shapes).sum()) > max_vertices:
        raise ValueError(f"{description} have too many shapes or vertices")
    if len(shapes):
        bounds = shapely.bounds(shapes)
        centre = np.array([window.east, window.north, window.east, window.north])
        if not np.isfinite(bounds).all() or np.any(np.abs(bounds - centre) > MAX_SOURCE_OFFSET):
            raise ValueError(f"{description} have coordinates outside the map's source region")


def _check_power(window: Window, power) -> None:
    _check_shapes(window, power, max_shapes=MAX_LINES, max_vertices=MAX_POWER_VERTICES, description="power lines")
    if len(power):
        lengths = shapely.length(power)
        if not np.isfinite(lengths).all() or lengths.sum() > MAX_LINE_POINTS * PYLON_SPACING:
            raise ValueError("power lines need more pylons than a map pack can hold")


def check_counts(window: Window, power, roads, names) -> None:
    """Every refusal for too many shapes, so a build can make them before its slow steps as well as where the shapes are used."""
    _check_power(window, power)
    _check_shapes(window, roads, max_shapes=MAX_SOURCE_ROADS, max_vertices=MAX_ROAD_VERTICES, description="roads")
    _check_shapes(window, names, max_shapes=MAX_NAMES, max_vertices=MAX_NAMES, description="place names")


class OpenMap:
    def __init__(self, data_root: str, window: Window):
        self.window = window
        self.layers = []
        for square in window.squares():
            found = glob(os.path.join(data_root, f"openmap_{square.lower()}", "*.zip"))
            if not found:
                raise SystemExit(f"OS OpenMap Local for square {square} is not in {data_root}. Download it first.")
            with zipfile.ZipFile(found[0]) as z:
                names = {match.group(1): n for n in (m.filename for m in safe_archive_members(z)) if (match := re.search(r"_([A-Za-z_]+)\.shp$", n))}
            self.layers.append((found[0], names))

    def read(self, layer: str, fields: list[str] | None = None) -> tuple[np.ndarray, dict]:
        w = self.window
        shapes, values = [], {f: [] for f in fields or []}
        for path, names in self.layers:
            if layer not in names:
                continue
            meta, _, geometry, data = read_shapefile(path, names[layer], bbox=(w.west, w.south, w.right, w.top), columns=fields or [], force_2d=True)
            shapes.append(shapely.from_wkb(geometry))
            for name, column in zip(meta["fields"], data):
                values[name].append(column)
        if not shapes:
            return np.array([], dtype=object), {f: np.array([]) for f in fields or []}
        return np.concatenate(shapes), {k: np.concatenate(v) for k, v in values.items()}


def burn(shapes, value: int, out: np.ndarray, transform) -> None:
    if len(shapes):
        rasterize(((mapping(s), value) for s in shapes), out=out, transform=transform, default_value=value)


def cover_grid(window: Window, wood, houses, power, water, open_sea: np.ndarray) -> np.ndarray:
    """4 water, 3 power line corridor, 2 built, 1 woodland, 0 open. The same classes as generated terrain."""
    _check_power(window, power)  # before buffering and rasterising any untrusted line
    transform = from_origin(window.west - CELL / 2, window.top + CELL / 2, CELL, CELL)
    cover = np.zeros((window.side, window.side), "uint8")
    burn(wood, 1, cover, transform)
    if len(power):
        burn(shapely.buffer(power, CORRIDOR_M), 3, cover, transform)
    burn(houses, 2, cover, transform)
    burn(water, 4, cover, transform)
    cover[open_sea] = 4  # OS tidal water stops short of the open sea
    return cover


def to_scene(window: Window, x, y) -> list[float]:
    """Metres from the pack's middle: x east, z south, as the game's scene axes run."""
    return [round(float(x - window.east), 1), round(float(window.north - y), 1)]


def building_box(window: Window, envelope) -> list[float] | None:
    if not isinstance(envelope, shapely.Polygon):  # a building with no area has a line or a point for its envelope
        return None
    corners = np.array(envelope.exterior.coords)[:4]
    if len(corners) < 4:
        return None
    along, across = corners[1] - corners[0], corners[2] - corners[1]
    middle = corners.mean(axis=0)
    return [*to_scene(window, *middle), round(float(np.hypot(*along)), 1), round(float(np.hypot(*across)), 1), 8, round(float(np.arctan2(along[1], along[0])), 3)]


def grid_heights(window: Window, houses, bldg: np.ndarray) -> np.ndarray:
    """A height for each house from the 20 m grid: the 90th percentile of the building heights at the posts inside its outline, so a
    wide building is not just as tall as the post under its middle. NaN for a house with no built post inside it."""
    ids = np.zeros(bldg.shape, "int32")
    solid = [(mapping(s), n) for n, s in enumerate(houses, 1) if not s.is_empty]
    if solid:
        rasterize(solid, out=ids, transform=from_origin(window.west - CELL / 2, window.top + CELL / 2, CELL, CELL))
    keys = np.arange(len(houses), dtype="int64")
    counted = roofs.count_roofs(np.zeros(bldg.shape, "float32"), np.where(bldg > 0, bldg, np.nan).astype("float32"), ids, keys)
    return roofs.roof_heights(keys, [(counted["roofs"], counted["roof_counts"])])


def roads_kept(window: Window, roads) -> np.ndarray:
    """The roads the game can draw: all of them, or for a city the nearest the middle. Only simple lines are drawn."""
    kept = shapely.get_type_id(roads) == 1  # LineString
    points = shapely.get_num_coordinates(roads) * kept
    if kept.sum() > MAX_ROADS or points.sum() > MAX_ROAD_POINTS:
        order = np.argsort(shapely.distance(roads, shapely.Point(window.east, window.north)), kind="stable")
        order = order[kept[order]]
        fits = (np.cumsum(points[order]) <= MAX_ROAD_POINTS) & (np.arange(len(order)) < MAX_ROADS)
        kept = np.zeros(len(roads), bool)
        kept[order[fits]] = True
    return kept


def feature_lists(window: Window, houses, power, roads, road_fields, names, name_fields, bldg: np.ndarray, heights: np.ndarray | None = None,
                  parts: dict | None = None, landmarks: list | None = None) -> dict:
    """What the game draws. `heights` is each house's own height, from the 1 m lidar (terrain.lidar) or an OpenStreetMap tag. Where
    that is NaN or absent, the height is the 20 m grid's inside the house's outline, then the grid's under its middle, then 8 m.

    parts: "base" and "roof" for each house, metres from the ground to where it starts (a tower's spire, a walkway) and of a pointed
    roof on top. A house with either is a row of eight: x, z, width, depth, height, angle, base, roof. landmarks: more name rows.

    "shapes" is each building's outline, in the order of "buildings": it is for packfile.write_pack, not one of the features written."""
    check_counts(window, power, roads, names)
    rows, source = [], []
    own = grid_heights(window, houses, bldg)
    if heights is not None:
        own = np.where(np.isfinite(heights), heights, own)
    for n, row in enumerate(map(lambda e: building_box(window, e), shapely.oriented_envelope(houses))):
        if row:
            i, j = int(round((row[0] + window.half) / CELL)), int(round((row[1] + window.half) / CELL))
            if np.isfinite(own[n]):
                row[4] = max(1, int(own[n]))  # a footprint the lidar finds flat is still drawn, as a slab
            elif 0 <= i < window.side and 0 <= j < window.side and bldg[j, i]:
                row[4] = int(bldg[j, i])
            if parts is not None and (parts["base"][n] > 0 or parts["roof"][n] > 0):
                base = round(float(parts["base"][n]), 1) if parts["base"][n] < row[4] - 1 else 0  # a tag past the top is a slip
                row += [base, round(min(float(parts["roof"][n]), (row[4] - base) * 0.75), 1)]
            rows.append(row)
            source.append(n)
    # Nearest the middle first, always: a city has more than the game draws, and packfile.py may cut the list again for size, so both
    # cuts keep the start of this order and a building's outline stays beside it. Line of sight still has them all, from the bldg grid
    order = sorted(range(len(rows)), key=lambda n: rows[n][0] ** 2 + rows[n][1] ** 2)[:MAX_BUILDINGS]
    rows, shapes = [rows[n] for n in order], np.asarray(houses, dtype=object)[[source[n] for n in order]]
    lines = []
    line_points = 0
    for line in power:
        if line.geom_type == "LineString" and line.length > 0:
            if len(lines) >= MAX_LINES:
                raise ValueError("a map pack has too many power lines")
            length = line.length
            if not math.isfinite(length) or length > (MAX_LINE_POINTS - line_points) * PYLON_SPACING:
                raise ValueError("power lines need more pylons than a map pack can hold")
            line_points += math.ceil(length / PYLON_SPACING)
            points = shapely.line_interpolate_point(line, np.arange(0, length, PYLON_SPACING))
            lines.append([to_scene(window, p.x, p.y) for p in points])
    road_rows = []
    simple_roads = shapely.simplify(roads, 5)
    for shape, cls, kept in zip(simple_roads, road_fields.get("CLASSIFICA", []), roads_kept(window, simple_roads)):
        if kept:
            road_rows.append([str(cls), [to_scene(window, x, y) for x, y in shape.coords]])
    name_rows = []
    for point, text, kind, height in zip(names, name_fields.get("DISTNAME", []), name_fields.get("CLASSIFICA", []), name_fields.get("FONTHEIGHT", [])):
        if text:
            if len(str(kind)) > 64 or len(str(height)) > 32:
                raise ValueError("place name labels are too long")
            name_rows.append([str(text)[:80], str(kind), str(height), *to_scene(window, point.x, point.y)])
    name_rows += (landmarks or [])[:MAX_NAMES - len(name_rows)]
    return {"buildings": rows, "lines": lines, "roads": road_rows, "names": name_rows, "shapes": shapes}

"""Map packs from anywhere else in the northern hemisphere, from worldwide open data, for places Great Britain's and Estonia's own data
do not reach (a desert, say). The pack is on UTM, with its zone folded into the easting the game reads (frontend/src/sim/grids.js):
zone x 1,000,000 plus the UTM easting, so a position still says which grid it is on.

- Heights: the Copernicus DEM GLO-30 (copernicus.py), a 30 m surface model, so woods and buildings are part of its heights.
- Woods and water: ESA WorldCover 2021, 10 m land cover from Sentinel-1 and -2, read straight from its cloud-optimised files.
- Buildings, roads, power lines and place names: OpenStreetMap, from one Overpass API query for the pack's area.
- Satellite picture: Sentinel-2, as for Great Britain (pictures.satellite). There is no national map picture.

Each source says something about where the pack is: the Copernicus and WorldCover tiles cover whole degrees (1 and 3), but the Overpass
query and the satellite search name the pack's own area."""

import json
import math
import re
import urllib.parse
import urllib.request

import numpy as np
import rasterio
import shapely
from pyproj import Transformer
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.warp import reproject, transform_bounds
from rasterio.windows import from_bounds

from . import copernicus, features
from .estonia import Inputs
from .estonia_files import AGENT, _retrying
from .grid import CELL, Window
from .source_limits import read_capped

UTM_ZONE_M = 1_000_000
MAX_LAT = 84  # UTM stops here; the far north is UPS
CENTRE = re.compile(r"\s*(-?\d{1,2}(?:\.\d+)?)\s*,\s*(-?\d{1,3}(?:\.\d+)?)\s*")

OVERPASS = "https://overpass-api.de/api/interpreter"
MAX_OVERPASS_BYTES = 400_000_000
WORLDCOVER = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif"
TREES, MANGROVES, WATER_CLASS = 10, 95, 80  # WorldCover classes: tree cover, mangroves, permanent water bodies

# OpenStreetMap's road classes as the game's (map-texture.js ROADS). Paths, tracks and the like are left out, as OS leaves out paths.
ROAD_CLASS = {"motorway": "Motorway", "motorway_link": "Motorway", "trunk": "Primary", "trunk_link": "Primary", "primary": "A Road", "primary_link": "A Road",
              "secondary": "B Road", "secondary_link": "B Road", "tertiary": "Minor", "tertiary_link": "Minor", "unclassified": "Local",
              "residential": "Local", "living_street": "Local", "service": "Restricted"}
NAME_SIZE = {"city": "Large", "town": "Large", "village": "Medium", "suburb": "Medium", "hamlet": "Small", "isolated_dwelling": "Small"}

CREDITS = {
    "heights": "Heights: produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under "
               "COPERNICUS by the European Union and ESA; all rights reserved",
    "osm": "Buildings, roads, power lines and names © OpenStreetMap contributors, under the Open Database Licence 1.0",
    "landcover": "Woods and water: © ESA WorldCover project 2021, contains modified Copernicus Sentinel data (2021) processed by the ESA WorldCover "
                 "consortium, CC BY 4.0",
}


def parse_centre(text: str) -> tuple[float, float] | None:
    """'35.557,-115.468' to latitude and longitude, or None if it is not one. Northern hemisphere only, as every pack is."""
    match = CENTRE.fullmatch(text)
    if not match:
        return None
    lat, lon = float(match.group(1)), float(match.group(2))
    if not (0 < lat < MAX_LAT and -180 <= lon <= 180):
        raise SystemExit("A world map's middle must be in the northern hemisphere, below 84° N, given as latitude,longitude")
    return lat, lon


def utm_zone(lon: float) -> int:
    return min(60, math.floor((lon + 180) / 6) + 1)


def utm_crs(zone: int) -> int:
    return 32600 + zone


def window_at(lat: float, lon: float, half: int) -> tuple[Window, int]:
    """The window round this point on its UTM zone's grid, its middle on a whole kilometre as other packs are, and the zone."""
    zone = utm_zone(lon)
    east, north = Transformer.from_crs(4326, utm_crs(zone), always_xy=True).transform(lon, lat)
    return Window(int(east) // 1000 * 1000, int(north) // 1000 * 1000, half), zone


def degrees_box(window: Window, crs: int) -> tuple[float, float, float, float]:
    """West, south, east and north of the window in degrees, with a little to spare."""
    west, south, east, north = transform_bounds(crs, 4326, window.west - CELL, window.south - CELL, window.right + CELL, window.top + CELL, densify_pts=21)
    return west, south, east, north


# ---- land cover ----

def worldcover_tiles(box: tuple[float, float, float, float]) -> list[str]:
    """WorldCover's 3 degree tiles over a box, named by their south west corner."""
    west, south, east, north = box
    return [f"{'N' if y >= 0 else 'S'}{abs(y):02d}{'E' if x >= 0 else 'W'}{abs(x):03d}"
            for y in range(math.floor(south / 3) * 3, math.floor(north / 3) * 3 + 1, 3) for x in range(math.floor(west / 3) * 3, math.floor(east / 3) * 3 + 1, 3)]


def land_cover(window: Window, crs: int, say) -> np.ndarray:
    """WorldCover's class at each post (0 where no tile reached), taking the commonest 10 m class in each 20 m cell."""
    box = degrees_box(window, crs)
    out = np.zeros((window.side, window.side), "uint8")
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MAX_RETRY="4", GDAL_HTTP_RETRY_DELAY="5"):
        for tile in worldcover_tiles(box):
            url = WORLDCOVER.format(tile=tile)
            try:
                with rasterio.open(url, driver="GTiff") as tif:
                    if tif.crs is None or tif.crs.to_epsg() != 4326 or tif.count != 1 or tif.dtypes[0] != "uint8":
                        raise SystemExit(f"WorldCover tile {tile} is not what it should be")
                    part = from_bounds(*box, transform=tif.transform).round_offsets().round_lengths().intersection(
                        rasterio.windows.Window(0, 0, tif.width, tif.height))
                    if part.width * part.height > 120_000_000:
                        raise SystemExit("the WorldCover read would be too large")
                    pixels = tif.read(1, window=part)
                    here = np.zeros_like(out)
                    reproject(pixels, here, src_transform=tif.window_transform(part), src_crs=tif.crs, dst_transform=from_origin(window.west - CELL / 2, window.top + CELL / 2, CELL, CELL),
                              dst_crs=crs, src_nodata=0, dst_nodata=0, resampling=Resampling.mode)
                    out = np.where(out == 0, here, out)
                    say(f"WorldCover {tile}: {part.width} x {part.height} pixels read")
            except rasterio.errors.RasterioIOError as problem:
                say(f"WorldCover {tile}: not read ({str(problem)[:80]}), so its woods and water come from OpenStreetMap only")
    return out


# ---- OpenStreetMap ----

def overpass_query(box: tuple[float, float, float, float]) -> str:
    west, south, east, north = box
    b = f"({south:.5f},{west:.5f},{north:.5f},{east:.5f})"
    roads = "|".join(ROAD_CLASS)
    return (f"[out:json][timeout:600][maxsize:{MAX_OVERPASS_BYTES}];("
            f'way["building"]{b};way["highway"~"^({roads})$"]{b};way["power"="line"]{b};way["power"="minor_line"]["voltage"]{b};'
            f'way["natural"="wood"]{b};way["landuse"="forest"]{b};way["natural"="water"]{b};way["waterway"="riverbank"]{b};'
            f'node["place"~"^({"|".join(NAME_SIZE)})$"]["name"]{b};);out geom;')


def fetch_osm(box: tuple[float, float, float, float], say) -> dict:
    query = overpass_query(box)
    def attempt() -> bytes:
        request = urllib.request.Request(OVERPASS, data=urllib.parse.urlencode({"data": query}).encode(), headers={**AGENT, "Content-Type": "application/x-www-form-urlencoded"})
        with urllib.request.urlopen(request, timeout=900) as reply:
            return read_capped(reply, MAX_OVERPASS_BYTES, "the OpenStreetMap answer")
    say("asking OpenStreetMap (Overpass) for buildings, roads, power lines, woods, water and names")
    data = _retrying(attempt, "the OpenStreetMap query")
    found = json.loads(data)
    if not isinstance(found, dict) or not isinstance(found.get("elements"), list):
        raise SystemExit("OpenStreetMap gave an unexpected answer")
    if found.get("remark"):
        say(f"OpenStreetMap says: {str(found['remark'])[:200]}")
    return found


def osm_shapes(found: dict, crs: int) -> dict:
    """The answer as shapes on the pack's grid: buildings, woods and water as polygons, roads and power lines as lines, names as points."""
    to_grid = Transformer.from_crs(4326, crs, always_xy=True)
    shapes = {"houses": [], "wood": [], "water": [], "roads": [], "road_class": [], "power": [], "names": [], "name": [], "size": []}

    def line_of(element):
        points = element.get("geometry") or []
        if len(points) < 2 or not all(isinstance(p, dict) and "lat" in p and "lon" in p for p in points):
            return None
        x, y = to_grid.transform([p["lon"] for p in points], [p["lat"] for p in points])
        return np.column_stack([x, y])

    def ring(element):
        xy = line_of(element)
        if xy is None or len(xy) < 4 or not np.allclose(xy[0], xy[-1]):
            return None
        shape = shapely.Polygon(xy)
        return shape if shape.is_valid and shape.area > 0 else shapely.make_valid(shape)

    for element in found["elements"]:
        tags = element.get("tags") or {}
        kind = element.get("type")
        if kind == "node" and tags.get("name") and tags.get("place") in NAME_SIZE:
            x, y = to_grid.transform(element.get("lon"), element.get("lat"))
            shapes["names"].append(shapely.Point(x, y)); shapes["name"].append(str(tags["name"])[:80]); shapes["size"].append(NAME_SIZE[tags["place"]])
        elif kind != "way":
            continue
        elif "building" in tags:
            if (shape := ring(element)) is not None:
                shapes["houses"].append(shape)
        elif tags.get("highway") in ROAD_CLASS:
            if (xy := line_of(element)) is not None:
                shapes["roads"].append(shapely.LineString(xy)); shapes["road_class"].append(ROAD_CLASS[tags["highway"]])
        elif tags.get("power") in ("line", "minor_line"):
            if (xy := line_of(element)) is not None:
                shapes["power"].append(shapely.LineString(xy))
        elif tags.get("natural") == "wood" or tags.get("landuse") == "forest":
            if (shape := ring(element)) is not None:
                shapes["wood"].append(shape)
        elif tags.get("natural") == "water" or tags.get("waterway") == "riverbank":
            if (shape := ring(element)) is not None:
                shapes["water"].append(shape)
    out = {}
    for key, values in shapes.items():
        out[key] = np.empty(len(values), dtype=object)
        out[key][:] = values  # filled one by one, so numpy never tries to unpack a shape into an array of its points
    return out


# ---- the whole source ----

def gather(data_root: str, window: Window, zone: int, say, fetch: bool) -> tuple[Inputs, np.ndarray]:
    """Everything the rest of the build needs, and WorldCover's class at each post, which the build lays over the cover grid."""
    crs = utm_crs(zone)
    if fetch:
        copernicus.ensure(data_root, window, say, crs)
    ground, wet = copernicus.heights(data_root, window, crs)
    if not np.isfinite(ground).any():
        raise SystemExit("There are no Copernicus heights for this place on this computer: build with --fetch")
    say(f"heights: {window.side} x {window.side} posts, {np.nanmin(ground):.1f} to {np.nanmax(ground):.1f} m, {(~np.isfinite(ground)).mean():.1%} with none")
    classes = land_cover(window, crs, say)
    found = osm_shapes(fetch_osm(degrees_box(window, crs), say), crs)
    say(f"OpenStreetMap: {len(found['houses'])} buildings, {len(found['roads'])} roads, {len(found['power'])} power lines, {len(found['wood'])} woods, "
        f"{len(found['water'])} waters, {len(found['names'])} names")
    features.check_counts(window, found["power"], found["roads"], found["names"])
    no_data = ~np.isfinite(ground) | wet
    base = np.nan_to_num(ground, nan=float(np.nanmin(ground))).astype("float32")
    inputs = Inputs(base, no_data, found["wood"], found["houses"], found["power"], found["water"], found["roads"], {"CLASSIFICA": found["road_class"]},
                    found["names"], {"DISTNAME": found["name"], "CLASSIFICA": np.full(len(found["names"]), "Populated Place", dtype=object), "FONTHEIGHT": found["size"]},
                    None)
    return inputs, classes


def lay_cover(cover: np.ndarray, classes: np.ndarray) -> np.ndarray:
    """WorldCover's woods and water where the OpenStreetMap shapes left the ground open: it maps far more of both in most places."""
    out = cover.copy()
    open_ground = out == 0
    out[open_ground & np.isin(classes, (TREES, MANGROVES))] = 1
    out[open_ground & (classes == WATER_CLASS)] = 4
    return out


def credits(sat_year: int | None) -> dict[str, str]:
    found = dict(CREDITS)
    if sat_year:
        found["satellite"] = f"Contains modified Copernicus Sentinel data {sat_year}"
    return found


def shifted(pictures: list[dict], zone: int) -> list[dict]:
    """Pictures placed on the game's eastings, which carry the zone."""
    return [{**p, "west": p["west"] + zone * UTM_ZONE_M} for p in pictures]

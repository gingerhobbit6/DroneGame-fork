"""Build a map pack: uv run --directory tools/mapbuild python -m mapbuild --centre "SU 22 66" --name "Savernake" --data <folder> --out <file>"""

import argparse
import os
import re
import sys
import time
import urllib.request
from datetime import date

import numpy as np

from . import beyond, download, estonia, features, fit, osm, packfile, pictures, terrain, world
from .estonia import Inputs
from .grid import Window, parse_grid_ref
from .source_limits import opener_handlers

WORLD_KM = 54  # a world is this wide (WORLD.radius in frontend/src/sim/config/world.js), so a pack must be wider

SOURCES = {
    "osmap": "Contains OS data © Crown copyright and database right",
    "lidar": "Contains Environment Agency information © Environment Agency and/or database right",
}


def british(data_root: str, window: Window, lidar_km: int, say, fetch_lidar: bool = True) -> Inputs:
    t50, no_tile = terrain.terrain50(data_root, window)
    say(f"Terrain 50: {window.side} x {window.side} posts, {t50.min():.1f} to {t50.max():.1f} m, {no_tile.mean():.1%} with no tile")
    source = features.OpenMap(data_root, window)
    wood, _ = source.read("Woodland")
    houses, _ = source.read("Building")
    power, _ = source.read("ElectricityTransmissionLine")
    surface, _ = source.read("SurfaceWater_Area")
    tidal, _ = source.read("TidalWater")
    roads, road_fields = source.read("Road", ["CLASSIFICA"])
    names, name_fields = source.read("NamedPlace", ["DISTNAME", "CLASSIFICA", "FONTHEIGHT"])
    say(f"OpenMap Local: {len(houses)} buildings, {len(wood)} woods, {len(roads)} roads, {len(names)} names")
    features.check_counts(window, power, roads, names)  # before the lidar, so a refusal does not throw an hour of fetching away
    grids = terrain.lidar(window, lidar_km * 500, houses, say, os.path.join(data_root, "lidar_cache"), fetch_lidar, os.path.join(data_root, "lidar_tiles")) if lidar_km else None
    return Inputs(t50, no_tile, wood, houses, power, np.concatenate([surface, tidal]), roads, road_fields, names, name_fields, grids)


def size_problem(size: int, lidar_km: int) -> str | None:
    """Why these widths cannot be built, or None. A pack as wide as a world is the least the game takes: the site cannot then be moved."""
    if size % 2 or lidar_km % 2 or not WORLD_KM <= size <= 80 or not 0 <= lidar_km <= size:
        return f"--size must be even, from {WORLD_KM} to 80, and --lidar-km must be even, non-negative and no bigger than --size"
    return None


def main(argv: list[str] | None = None) -> int:
    urllib.request.install_opener(urllib.request.build_opener(*opener_handlers()))  # every urlopen in the builder then refuses a redirect to plain http
    parser = argparse.ArgumentParser(prog="mapbuild", description="Build a Bombadil map pack from open data.")
    parser.add_argument("--centre", required=True, help='the middle of the pack, as a grid reference such as "SU 22 66", as easting,northing on the British or Estonian grid, '
                        'or anywhere else in the northern hemisphere as latitude,longitude in decimal degrees such as "35.557,-115.468" (world.py)')
    parser.add_argument("--name", required=True, help="the name shown in the game")
    parser.add_argument("--data", required=True, help="the folder of downloads: terrain50, openmap_su, vmd_su and so on, or the national files for Estonia")
    parser.add_argument("--out", required=True, help="the .sgmap file to write")
    parser.add_argument("--size", type=int, default=70, help="the width of the pack in km (default 70: a 54 km world, with 8 km of room to move it each way). 54 is the least: exactly one world, with the site fixed at the middle")
    parser.add_argument("--lidar-km", type=int, default=54, help="the width of the middle part with lidar heights, in km. 0 for none. In Great Britain, England only.")
    parser.add_argument("--fetch", action="store_true", help="download any files that are missing from --data")
    parser.add_argument("--no-satellite", action="store_true", help="leave out the satellite picture")
    parser.add_argument("--saved-lidar-only", action="store_true", help="in Great Britain, use only the lidar squares an earlier build kept, and fetch none: the rest gets Terrain 50 heights")
    parser.add_argument("--osm", help="in Great Britain, an OpenStreetMap extract (.osm.pbf, such as Geofabrik's greater-london-latest) whose buildings, "
                        "building parts and landmark names replace OS blocks where it maps them. The pack then carries the ODbL credit")
    args = parser.parse_args(argv)
    if size_problem(args.size, args.lidar_km):
        parser.error(size_problem(args.size, args.lidar_km))

    began = time.time()
    say = lambda text: print(f"[{time.time() - began:5.0f}s] {text}", flush=True)
    anywhere = re.fullmatch(r"\s*-?\d{1,2}(\.\d+)?\s*,\s*-?\d{1,3}(\.\d+)?\s*", args.centre) and "." in args.centre  # latitude,longitude: world.py
    zone = None
    if anywhere:
        if args.osm:
            parser.error("--osm is for British packs: a world pack's buildings come from OpenStreetMap already")
        if args.lidar_km:
            say("a world pack has no lidar, so --lidar-km is taken as 0")
            args.lidar_km = 0
        window, zone = world.window_at(*world.parse_centre(args.centre), args.size * 500)
        crs, estonian = world.utm_crs(zone), False
        say(f"UTM zone {zone}N, middle at {window.east} E, {window.north} N")
    else:
        east, north = map(int, args.centre.split(",")) if re.fullmatch(r"\d{1,6},\d{1,7}", args.centre) else parse_grid_ref(args.centre)
        window = Window(east // 1000 * 1000, north // 1000 * 1000, args.size * 500)
        estonian = north >= estonia.FIRST_NORTH
        if estonian and args.osm:
            parser.error("--osm is for British packs: Estonia's buildings come from ETAK")
        crs = estonia.CRS if estonian else pictures.BRITISH_CRS
    position = fit.geo_fit(window, crs)  # first, so a refusal does not waste an hour of downloads
    if args.fetch and not anywhere:
        if estonian:
            estonia.ensure(args.data, bool(args.lidar_km), say)
        else:
            download.ensure(args.data, window.squares(), say)

    if anywhere:
        source, classes = world.gather(args.data, window, zone, say, args.fetch)
    else:
        source = estonia.gather(args.data, window, args.lidar_km, say, args.fetch) if estonian else british(args.data, window, args.lidar_km, say, not args.saved_lidar_only)
    cover = features.cover_grid(window, source.wood, source.houses, source.power, source.water, source.no_data)
    if anywhere:
        cover = world.lay_cover(cover, classes)
    ground, canopy, bldg, cover = terrain.combine(window, source.base, source.lidar, cover, cover == 1, cover == 2)
    grids = packfile.Grids(ground, canopy, bldg, cover)
    packfile.check(grids)

    heights = source.lidar.get("heights") if source.lidar else None
    if heights is not None:
        say(f"buildings: {int(np.isfinite(heights).sum())} of {len(heights)} have a height from the lidar inside their own outline")
    houses, parts = source.houses, None
    if args.osm:  # shortcut: OpenStreetMap buildings with no height tag take the 20 m grid's, not the lidar's. Count roofs inside them to fix
        parts = osm.buildings(args.osm, window, source.houses, heights, features.MAX_NAMES - len(source.names), say)
        houses, heights = parts["shapes"], parts["heights"]
    feature_lists = features.feature_lists(window, houses, source.power, source.roads, source.road_fields, source.names, source.name_fields, bldg, heights,
                                           parts, parts and parts["landmarks"])
    shapes = feature_lists.pop("shapes")
    if len(feature_lists["buildings"]) < len(houses):
        say(f"buildings: the {len(feature_lists['buildings'])} nearest the middle are drawn, of {len(houses)}; line of sight has every building")
    map_pictures = [] if anywhere else estonia.base_map(window, say) if estonian else pictures.os_map(args.data, window, say)  # no national map elsewhere
    if estonian and source.past.any():  # the basic map is blank past the border, so the game shades that ground from its heights
        feature_lists["beyond"] = beyond.rings(window, beyond.reaching(window, beyond.blank_posts(window, map_pictures), source.past))
        say(f"past the border: {len(feature_lists['beyond'])} outlines to shade from heights")
    this_year = date.today().year
    sat_pictures, sat_year = ([], None) if args.no_satellite else pictures.satellite(window, [this_year - 1, this_year - 2], say, crs)

    if anywhere:
        credits = world.credits(sat_year)
        sat_pictures = world.shifted(sat_pictures, zone)
    elif estonian:
        credits = estonia.credits(args.lidar_km, this_year, source.copernicus, source.geonames)
    else:
        credits = {"osmap": f"{SOURCES['osmap']} {this_year}"}
        if args.lidar_km:
            credits["lidar"] = f"{SOURCES['lidar']} {this_year}"
        if args.osm:
            credits["osm"] = osm.CREDIT
    if sat_year:
        credits["satellite"] = f"Contains modified Copernicus Sentinel data {sat_year}"
    header = {
        "name": args.name[:80], "east": window.east + (zone or 0) * world.UTM_ZONE_M, "north": window.north, "half": window.half, "cell": 20, "N": window.side,
        "tier": "copernicus" if anywhere else "lidar" if args.lidar_km else "terrain50", "lidarHalf": args.lidar_km * 500, "built": date.today().isoformat(),
        "credits": credits, **position,
    }
    if anywhere:
        header["utmZone"] = zone
    written = packfile.write_pack(args.out, header, grids, feature_lists, map_pictures + sat_pictures, say, shapes, shape_origin=(window.east, window.north))
    say(f"wrote {args.out}: {os.path.getsize(args.out) / 1e6:.1f} MB, hash {written['gridsSha256'][:16]}, fit error {written['fitErrorM']} m")
    return 0


if __name__ == "__main__":
    sys.exit(main())

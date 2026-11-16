"""Give a British pack built before outlines its buildings as they stand, fetching nothing:
uv run --directory tools/mapbuild python -m mapbuild.reshape --pack old.sgmap --data <os folder> --out new.sgmap

The grids, pictures, position and name stay as they are, so the ground's fingerprint is the same and every world and laydown saved on
the pack still loads. Buildings, roads, names and power lines are read again from the OS OpenMap Local in --data, and with --osm the
buildings OpenStreetMap maps replace OS blocks (osm.py). A building's height is its OpenStreetMap tag, else the pack's own 20 m
building grid's, as the 1 m lidar it was made from was not kept: build the pack afresh for that."""

import argparse
import json
import os
import struct
import sys
import time
import zlib

import numpy as np

from . import estonia, features, osm, packfile
from .grid import Window

GRIDS = {"ground": "<f4", "canopy": "u1", "bldg": "u1", "cover": "u1"}
MAX_HEADER = 1 << 20
MAX_SIDE = 4001  # posts: MAX_N in frontend/src/sim/world-pack.js
NOT_PICTURE_DETAILS = ("name", "offset", "length", "rawLength")


def _unpack(blob: bytes, raw_length: int) -> bytes:
    """Stops at the size the grid must be, so a damaged pack cannot unpack without end."""
    data = zlib.decompressobj(31).decompress(blob, raw_length + 1)
    if len(data) != raw_length:
        raise ValueError("a grid is not the size its pack says")
    return data


def read_pack(path: str) -> tuple[dict, packfile.Grids, list[dict]]:
    """The header, grids and pictures of a pack of either version. Its features and outlines are not read: they are made again."""
    if os.path.getsize(path) > packfile.MAX_PACK_BYTES:
        raise SystemExit(f"{path} is larger than any map pack")
    with open(path, "rb") as file:
        data = file.read()
    try:
        if data[:5] != packfile.MAGIC or data[5] not in (1, packfile.VERSION):
            raise ValueError("not a map pack this builder reads")
        length = struct.unpack("<I", data[6:10])[0]
        if length > MAX_HEADER:
            raise ValueError("its header is too long")
        header, start = json.loads(data[10:10 + length]), 10 + length
        side = header["N"]
        if not isinstance(side, int) or not 0 < side <= MAX_SIDE or side % 2 == 0 or header["half"] != (side - 1) * 10 or header["cell"] != 20:
            raise ValueError("its grid is not one the game uses")
        grids, pictures = {}, []
        for section in header["sections"]:
            blob = data[start + section["offset"]:start + section["offset"] + section["length"]]
            if section["name"] in GRIDS:
                kind = np.dtype(GRIDS[section["name"]])
                grids[section["name"]] = np.frombuffer(_unpack(blob, side * side * kind.itemsize), kind).reshape(side, side)
            elif section["name"].startswith("picture"):
                pictures.append({**{k: v for k, v in section.items() if k not in NOT_PICTURE_DETAILS}, "data": blob})
        return header, packfile.Grids(**grids), pictures
    except (KeyError, TypeError, ValueError, IndexError, struct.error, zlib.error) as problem:
        raise SystemExit(f"{path} is damaged or is not a map pack: {problem}") from problem


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mapbuild.reshape", description="Give a British map pack its building outlines, keeping its ground and pictures.")
    parser.add_argument("--pack", required=True, help="the .sgmap file to read. It is not changed")
    parser.add_argument("--data", required=True, help="the folder of OS downloads the pack was built from, with openmap_tq and so on")
    parser.add_argument("--out", required=True, help="the .sgmap file to write, which must be another file")
    parser.add_argument("--osm", help="an OpenStreetMap extract (.osm.pbf) whose buildings, parts and landmark names replace OS blocks where it maps them")
    args = parser.parse_args(argv)
    if os.path.exists(args.out) and os.path.samefile(args.out, args.pack):  # by the file itself: another spelling or a link is the same pack
        parser.error("--out must not be the pack itself: the old pack is the only copy of its lidar heights")
    began = time.time()
    say = lambda text: print(f"[{time.time() - began:5.0f}s] {text}", flush=True)
    header, grids, pictures = read_pack(args.pack)
    if header["north"] >= estonia.FIRST_NORTH:
        raise SystemExit("only a British pack can be reshaped: build an Estonian one again")
    window = Window(header["east"], header["north"], header["half"])
    source = features.OpenMap(args.data, window)
    houses, _ = source.read("Building")
    power, _ = source.read("ElectricityTransmissionLine")
    roads, road_fields = source.read("Road", ["CLASSIFICA"])
    names, name_fields = source.read("NamedPlace", ["DISTNAME", "CLASSIFICA", "FONTHEIGHT"])
    say(f"OpenMap Local: {len(houses)} buildings, {len(roads)} roads, {len(names)} names")
    kept = {k: v for k, v in header.items() if k not in ("gridsSha256", "sections")}
    heights = parts = None
    if args.osm:
        parts = osm.buildings(args.osm, window, houses, None, features.MAX_NAMES - len(names), say)
        houses, heights = parts["shapes"], parts["heights"]
        kept["credits"] = {**kept.get("credits", {}), "osm": osm.CREDIT}
    lists = features.feature_lists(window, houses, power, roads, road_fields, names, name_fields, grids.bldg, heights, parts, parts and parts["landmarks"])
    shapes = lists.pop("shapes")
    written = packfile.write_pack(args.out, kept, grids, lists, pictures, say, shapes)
    if written["gridsSha256"] != header["gridsSha256"]:  # the grids are written as they were read, so this is a fault here, not in the pack
        os.remove(args.out)
        raise SystemExit("the ground did not come through unchanged, so nothing was written")
    outlined = next(s for s in written["sections"] if s["name"] == "outlines")
    say(f"wrote {args.out}: {os.path.getsize(args.out) / 1e6:.1f} MB, {len(lists['buildings'])} buildings, outlines {outlined['rawLength'] / 1e6:.1f} MB, the same ground ({written['gridsSha256'][:16]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

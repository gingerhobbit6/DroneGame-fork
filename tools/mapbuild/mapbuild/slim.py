"""Make a smaller copy of a map pack, for a build that must run on a weak computer:
uv run --directory tools/mapbuild python -m mapbuild.slim --pack big.sgmap --out small.sgmap

The grids are copied exactly as they are, so the ground's fingerprint is the same and every world and laydown saved on the pack still
loads. What goes: the satellite picture (and so the hybrid view, which is the satellite with the map's lines over it); the map pictures are
shrunk to a fraction of their size and saved as JPEG; and the buildings drawn are cut to the nearest --buildings to the middle, with
their outlines. Roads, place names and power lines stay. Line of sight reads the building grid, which has every building, so the cut
changes only what is drawn. The pack it is made from is never written to."""

import argparse
import gzip
import json
import os
import struct
import sys
import time
import warnings
import zlib

import numpy as np
import rasterio
from rasterio.errors import NotGeoreferencedWarning
from rasterio.io import MemoryFile

from . import packfile
from .reshape import GRIDS, MAX_HEADER, MAX_SIDE, NOT_PICTURE_DETAILS, _unpack

warnings.filterwarnings("ignore", category=NotGeoreferencedWarning)
DROPPED_LAYERS = ("satellite",)  # the hybrid view is this picture with the map's lines drawn over it, so it goes too
DEFAULT_BUILDINGS = 60_000
DEFAULT_SHRINK = 2
DEFAULT_QUALITY = 80
MAX_PICTURE_SIDE = 20_000  # pixels: a picture the game would read is far smaller (MAX_PIXELS in frontend/src/api/pack-store.js)
OUTLINE_HEAD = 12  # three unsigned 32-bit counts: buildings, rings, corners (outlines.py)


def read_pack(path: str) -> tuple[dict, packfile.Grids, dict, bytes | None, list[dict]]:
    """The header, grids, features, outlines (None in a version 1 pack) and pictures of a pack. The grids must match their own fingerprint."""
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
        if not isinstance(side, int) or not 0 < side <= MAX_SIDE or side % 2 == 0:
            raise ValueError("its grid is not one the game uses")
        grids, pictures, features, outlines = {}, [], None, None
        for section in header["sections"]:
            blob = data[start + section["offset"]:start + section["offset"] + section["length"]]
            if len(blob) != section["length"]:
                raise ValueError("a section runs past the end of the file")
            if section["name"] in GRIDS:
                kind = np.dtype(GRIDS[section["name"]])
                grids[section["name"]] = np.frombuffer(_unpack(blob, side * side * kind.itemsize), kind).reshape(side, side)
            elif section["name"] == "features":
                features = json.loads(_unpack(blob, section["rawLength"]))
            elif section["name"] == "outlines":
                outlines = _unpack(blob, section["rawLength"])
            elif section["name"].startswith("picture"):
                pictures.append({**{k: v for k, v in section.items() if k not in NOT_PICTURE_DETAILS}, "data": blob})
        if features is None or set(grids) != set(GRIDS):
            raise ValueError("it lacks a grid or its features")
        grids = packfile.Grids(**grids)
        if packfile.grids_hash(grids) != header["gridsSha256"]:
            raise ValueError("its grids do not match its own fingerprint")
        return header, grids, features, outlines, pictures
    except (KeyError, TypeError, ValueError, IndexError, struct.error, zlib.error) as problem:
        raise SystemExit(f"{path} is damaged or is not a map pack: {problem}") from problem


def nearest_first(rows: list) -> bool:
    """Whether the buildings are listed nearest the middle first, which the cut relies on to keep the ones around the site."""
    if len(rows) < 2:
        return True
    near = np.array([row[0] ** 2 + row[1] ** 2 for row in rows], dtype="float64")
    return bool((np.diff(near) >= -1e-6 * (1 + near[1:])).all())


def cut_outlines(data: bytes, keep: int, count: int) -> bytes:
    """The outlines section (outlines.py) for just the first `keep` of its `count` buildings, which are the ones the features cut keeps."""
    total, rings, corners = struct.unpack("<3I", data[:OUTLINE_HEAD])
    rings_at = OUTLINE_HEAD + total + total % 2
    if total != count or len(data) != rings_at + 2 * rings + 4 * corners:
        raise ValueError("the outlines are not for these buildings")
    per_building = np.frombuffer(data, "u1", total, OUTLINE_HEAD)
    per_ring = np.frombuffer(data, "<u2", rings, rings_at)
    offsets = np.frombuffer(data, "<i2", 2 * corners, rings_at + 2 * rings).reshape(corners, 2)
    kept_rings = int(per_building[:keep].sum(dtype="int64"))
    kept_corners = int(per_ring[:kept_rings].sum(dtype="int64"))
    return (struct.pack("<3I", keep, kept_rings, kept_corners) + per_building[:keep].tobytes() + b"\0" * (keep % 2)
            + per_ring[:kept_rings].tobytes() + offsets[:kept_corners].tobytes())


def to_rgb(data: bytes) -> np.ndarray:
    """A picture's pixels as 3 x height x width, whatever way it was stored: a palette (the OS map), grey, or colour with or without alpha."""
    with MemoryFile(data) as memory, memory.open() as picture:
        if picture.width > MAX_PICTURE_SIDE or picture.height > MAX_PICTURE_SIDE or picture.dtypes[0] != "uint8":
            raise ValueError("a picture is larger or deeper than the game reads")
        bands = picture.read()
        if picture.count == 1:
            try:
                table = picture.colormap(1)
            except ValueError:  # no palette: grey
                table = None
            if table:
                lookup = np.array([table.get(i, (0, 0, 0, 255))[:3] for i in range(256)], dtype="uint8")
                return np.ascontiguousarray(lookup[bands[0]].transpose(2, 0, 1))
            return np.repeat(bands, 3, axis=0)
        return np.ascontiguousarray(bands[:3]) if picture.count >= 3 else np.repeat(bands[:1], 3, axis=0)


def shrink(rgb: np.ndarray, factor: int) -> np.ndarray:
    """Each factor x factor block of pixels averaged into one. An edge that is not a whole block repeats its last pixel, so the picture still covers its square."""
    if factor <= 1:
        return rgb
    _, height, width = rgb.shape
    rows, columns = -height % factor, -width % factor
    if rows or columns:
        rgb = np.pad(rgb, ((0, 0), (0, rows), (0, columns)), mode="edge")
    bands, height, width = rgb.shape
    blocks = rgb.reshape(bands, height // factor, factor, width // factor, factor).astype("uint32")
    return ((blocks.sum(axis=(2, 4)) + factor * factor // 2) // (factor * factor)).astype("uint8")


def jpeg(rgb: np.ndarray, quality: int) -> bytes:
    with MemoryFile() as memory:
        with memory.open(driver="JPEG", width=rgb.shape[2], height=rgb.shape[1], count=3, dtype="uint8", QUALITY=quality) as out:
            out.write(rgb)
        return memory.read()


def slim_pictures(pictures: list[dict], factor: int, quality: int, dropped: tuple = DROPPED_LAYERS) -> list[dict]:
    slimmed = []
    for picture in pictures:
        if picture.get("layer") in dropped:
            continue
        if picture.get("layer") == "satellite":  # kept whole: Sentinel-2's 10 m is already coarser than the OS map, and the demo opens on it
            slimmed.append(picture)
            continue
        data = jpeg(shrink(to_rgb(picture["data"]), factor), quality)
        slimmed.append({**picture, "type": "image/jpeg", "data": data})
    return slimmed


def slim(pack: str, out: str, buildings: int = DEFAULT_BUILDINGS, factor: int = DEFAULT_SHRINK, quality: int = DEFAULT_QUALITY,
         name: str | None = None, say=print, keep_satellite: bool = False, drop_map: bool = False) -> dict:
    """Writes the smaller pack and returns its header. The pack read is never changed, and a pack whose ground would not come through
    exactly the same is not written. keep_satellite keeps the satellite picture, at its full 10 m, for the satellite view. drop_map
    leaves out the map pictures (the OS map), for a pack only ever shown on satellite, such as the demo's; it needs keep_satellite."""
    if drop_map and not keep_satellite:
        raise SystemExit("--drop-map needs --keep-satellite: without either picture the pack would have no map to show")
    dropped = (("osmap",) if drop_map else ()) + (() if keep_satellite else DROPPED_LAYERS)
    if os.path.exists(out) and os.path.samefile(out, pack):  # by the file itself: another spelling or a link is the same pack
        raise SystemExit("--out must not be the pack itself: the old pack is the only copy of its ground and pictures")
    if buildings < 0 or factor < 1 or not 1 <= quality <= 100:
        raise SystemExit("--buildings must not be negative, --shrink at least 1 and --quality from 1 to 100")
    header, grids, features, outlines, pictures = read_pack(pack)
    rows = features.get("buildings", [])
    if len(rows) > buildings:
        if not nearest_first(rows):  # packs built before the game's cap kept the buildings in the order the survey gave them
            if outlines is not None:
                raise SystemExit("the buildings are not listed nearest the middle first, and their outlines go with them in that order: build the pack again")
            rows = sorted(rows, key=lambda row: row[0] ** 2 + row[1] ** 2)
        if outlines is not None:
            outlines = cut_outlines(outlines, buildings, len(rows))
        features = {**features, "buildings": rows[:buildings]}
    elif outlines is not None and struct.unpack("<I", outlines[:4])[0] != len(rows):
        raise SystemExit("the pack's outlines are not for its buildings")
    say(f"buildings: {min(len(rows), buildings)} drawn, of {len(rows)}; roads {len(features.get('roads', []))}, names {len(features.get('names', []))}, power lines {len(features.get('lines', []))} kept")
    slimmed = slim_pictures(pictures, factor, quality, dropped)
    say(f"pictures: {len(slimmed)} map pieces, {sum(len(p['data']) for p in slimmed) / 1e6:.1f} MB, of {len(pictures)} pieces, {sum(len(p['data']) for p in pictures) / 1e6:.1f} MB")
    kept = {k: v for k, v in header.items() if k not in ("gridsSha256", "sections")}
    kept["credits"] = {k: v for k, v in kept.get("credits", {}).items() if k not in dropped}  # no satellite shown, so none to credit
    if name:
        kept["name"] = name
    written = packfile.write_pack(out, kept, grids, features, slimmed, say, outline_data=outlines)
    if written["gridsSha256"] != header["gridsSha256"]:  # the grids are written as they were read, so this is a fault here, not in the pack
        os.remove(out)
        raise SystemExit("the ground did not come through unchanged, so nothing was written")
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mapbuild.slim", description="Write a smaller copy of a map pack with the same ground: no satellite, smaller map pictures, fewer buildings drawn.")
    parser.add_argument("--pack", required=True, help="the .sgmap file to read. It is not changed")
    parser.add_argument("--out", required=True, help="the .sgmap file to write, which must be another file")
    parser.add_argument("--buildings", type=int, default=DEFAULT_BUILDINGS, help="the most buildings (and outlines) to draw, nearest the middle first (default %(default)s)")
    parser.add_argument("--shrink", type=int, default=DEFAULT_SHRINK, help="shrink the map pictures to 1/N of their width and height (default %(default)s)")
    parser.add_argument("--quality", type=int, default=DEFAULT_QUALITY, help="JPEG quality of the map pictures, 1 to 100 (default %(default)s)")
    parser.add_argument("--name", help="a new name for the pack; the ground and so its fingerprint are not affected")
    parser.add_argument("--keep-satellite", action="store_true", help="keep the satellite picture at its full 10 m, so the pack still offers the satellite and hybrid views")
    parser.add_argument("--drop-map", action="store_true", help="leave out the map pictures (the OS map) too, for a pack only shown on satellite; needs --keep-satellite")
    args = parser.parse_args(argv)
    began = time.time()
    say = lambda text: print(f"[{time.time() - began:5.0f}s] {text}", flush=True)
    written = slim(args.pack, args.out, args.buildings, args.shrink, args.quality, args.name, say, args.keep_satellite, args.drop_map)
    say(f"wrote {args.out}: {os.path.getsize(args.pack) / 1e6:.1f} MB became {os.path.getsize(args.out) / 1e6:.1f} MB, the same ground ({written['gridsSha256'][:16]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

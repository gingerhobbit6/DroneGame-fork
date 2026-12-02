"""The .sgmap file: "SGMAP", a format version byte, a 4-byte little-endian header length, a JSON header, then the sections it lists."""

import gzip
import hashlib
import json
import os
import re
import struct
import tempfile
from dataclasses import dataclass

import numpy as np

from . import outlines

MAGIC = b"SGMAP"
VERSION = 2  # 2 added the outlines section, which a game that reads only version 1 refuses
MAX_FEATURES = 32 * 1024 * 1024  # MAX_FEATURES in frontend/src/api/pack-store.js: the game refuses a pack with more
MAX_PICTURES = 100
MAX_PICTURE_BYTES = 256 * 1024 * 1024
MAX_PACK_BYTES = 448 * 1024 * 1024


@dataclass
class Grids:
    """North to south. ground is metres ODN, rounded to 0.1, and the rest are 8-bit."""

    ground: np.ndarray
    canopy: np.ndarray
    bldg: np.ndarray
    cover: np.ndarray

    def raw(self) -> list[tuple[str, bytes]]:
        return [
            ("ground", self.ground.astype("<f4").tobytes()),
            ("canopy", self.canopy.astype("u1").tobytes()),
            ("bldg", self.bldg.astype("u1").tobytes()),
            ("cover", self.cover.astype("u1").tobytes()),
        ]


def check(grids: Grids) -> None:
    """A NaN height compares false in the game's line of sight test, which would silently report a clear line."""
    if not np.isfinite(grids.ground).all():
        raise ValueError("ground has values that are not finite")
    if not grids.ground.shape == grids.canopy.shape == grids.bldg.shape == grids.cover.shape:
        raise ValueError("grids differ in shape")
    if grids.ground.shape[0] != grids.ground.shape[1] or grids.ground.shape[0] % 2 == 0:
        raise ValueError("grids must be square, with a post at the centre")


def grids_hash(grids: Grids) -> str:
    digest = hashlib.sha256()
    for _, data in grids.raw():
        digest.update(data)
    return digest.hexdigest()


def encode_features(features: dict) -> bytes:
    return json.dumps(features, separators=(",", ":")).encode()


def thin_buildings(features: dict, limit: int) -> dict:
    """The features, drawing fewer buildings if they would be over `limit` bytes. A dense town can have more than the game reads.

    The buildings nearest the middle are kept, as with the count cap in features.py. Line of sight is unaffected: it reads the
    building grid, which has every building. If the buildings are not what makes it too big, the features come back unchanged."""
    rows = features.get("buildings")
    total = len(encode_features(features))
    if total <= limit or not rows:
        return features
    bare = len(encode_features({**features, "buildings": []}))
    if bare > limit:
        return features
    rows = sorted(rows, key=lambda r: r[0] ** 2 + r[1] ** 2)
    keep = int((limit - bare) / ((total - bare) / len(rows)) * 0.97)  # each building costs about the same; a little to spare
    while True:
        thinned = {**features, "buildings": rows[:keep]}
        if len(encode_features(thinned)) <= limit:
            return thinned
        keep = int(keep * 0.95)


def _remove_leftovers(folder: str, prefix: str) -> None:
    """A build killed at its time or storage limit runs no finally, so its temporary file would stay and count against the storage limit."""
    leftover = re.compile(re.escape(prefix) + r"[a-z0-9_]{8}\.part")  # only the names tempfile gives this pack, so nothing else in the folder is touched
    try:
        names = os.listdir(folder)
    except OSError:
        return
    for name in names:
        if leftover.fullmatch(name):
            try:
                os.remove(os.path.join(folder, name))
            except OSError:  # still open in another build, or not this user's to remove
                pass


def write_pack(path: str, header: dict, grids: Grids, features: dict, pictures: list[dict], say=None, shapes=None, outline_data: bytes | None = None,
               shape_origin: tuple[int, int] | None = None) -> dict:
    """pictures: { layer, west, top, width, height (metres), type, data }. Returns the header written. `say` is told of any thinning.

    shapes: the outline of each building in the features, in their order, nearest the middle first (features.feature_lists).
    outline_data: instead of shapes, an outlines section already encoded for exactly these buildings (slim.py cuts one down).
    shape_origin: the middle the shapes are measured from, when the header's easting is not on their grid (a UTM pack's carries its zone)."""
    folder, prefix = os.path.dirname(os.path.abspath(path)), f".{os.path.basename(path)}."
    _remove_leftovers(folder, prefix)
    check(grids)
    if len(pictures) > MAX_PICTURES or sum(len(picture["data"]) for picture in pictures) > MAX_PICTURE_BYTES:
        raise ValueError("the map pictures are larger than the game reads: build a smaller pack")
    sections, blobs, offset = [], [], 0

    def add(name: str, blob: bytes, raw_length: int, **extra) -> None:
        nonlocal offset
        sections.append({"name": name, "offset": offset, "length": len(blob), "rawLength": raw_length, **extra})
        blobs.append(blob)
        offset += len(blob)

    for name, data in grids.raw():
        add(name, gzip.compress(data, 6, mtime=0), len(data))
    text = encode_features(features)
    if len(text) > MAX_FEATURES:
        thinned = thin_buildings(features, MAX_FEATURES)
        if say and thinned is not features:
            say(f"buildings: the buildings, roads and names came to {len(text) / 1e6:.0f} MB, over the {MAX_FEATURES / 1e6:.0f} MB the game reads, "
                f"so the {len(thinned['buildings'])} buildings nearest the middle are drawn, of {len(features['buildings'])}. Line of sight still has them all")
        features, text = thinned, encode_features(thinned)
    if len(text) > MAX_FEATURES:
        raise ValueError(f"the buildings, roads and names come to {len(text) / 1e6:.0f} MB, more than the game reads: build a smaller pack")
    add("features", gzip.compress(text, 6, mtime=0), len(text))
    if shapes is not None:
        rows = features.get("buildings", [])
        shaped = outlines.encode(rows, shapes[:len(rows)], *(shape_origin or (header["east"], header["north"])))  # thinning keeps the nearest, which come first
        add("outlines", gzip.compress(shaped, 6, mtime=0), len(shaped))
    elif outline_data is not None:
        add("outlines", gzip.compress(outline_data, 6, mtime=0), len(outline_data))
    for index, picture in enumerate(pictures):
        meta = {k: v for k, v in picture.items() if k != "data"}
        add(f"picture{index}", picture["data"], len(picture["data"]), **meta)

    final = {**header, "gridsSha256": grids_hash(grids), "sections": sections}
    head = json.dumps(final, separators=(",", ":")).encode()
    if 10 + len(head) + offset > MAX_PACK_BYTES:
        raise ValueError("the map pack is larger than the game reads: build a smaller pack")
    part = None
    try:
        with tempfile.NamedTemporaryFile("wb", dir=folder, prefix=prefix, suffix=".part", delete=False) as out:
            part = out.name
            out.write(MAGIC + bytes([VERSION]) + struct.pack("<I", len(head)) + head)
            for blob in blobs:
                out.write(blob)
        os.replace(part, path)
    finally:
        if part and os.path.exists(part):
            os.remove(part)
    return final

"""The outlines section of a pack: the true shape of each building the game draws, where its box is not already that shape.

Little-endian. Three unsigned 32-bit counts: buildings, rings, corners. Then a byte a building for how many rings it has (0: its box
is its shape), a zero byte if that leaves an odd length, an unsigned 16-bit count of corners for each ring, and two signed 16-bit
numbers a corner: tenths of a metre east and south of the building's own x and z in the features. A building's first ring is its outer
wall and the rest are its courtyards. Read by frontend/src/sim/outlines.js, which refuses a building of more than MAX_CORNERS corners
or with a corner outside its box."""

import struct

import numpy as np
import shapely

BOX_FILLS = 0.98  # a building filling this much of its box is drawn as the box, which is most houses
SIMPLIFY_M = 0.5
MAX_CORNERS = 1024  # a building: MAX_CORNERS in frontend/src/sim/outlines.js, which refuses a pack with more. London's largest has 323
MAX_BYTES = 16 * 1024 * 1024  # MAX_OUTLINES in frontend/src/api/pack-store.js, which refuses a larger section
SLACK = 5 # tenths of a metre a corner may lie past its box, for rounding: the game allows 10
POLYGON = 3


def encode(rows: list, shapes, east: int, north: int) -> bytes:
    """rows: the buildings as the features list them. shapes: each one's outline on the national grid, in the same order."""
    count = len(rows)
    rings_of, corners_of, offsets = np.zeros(count, "uint8"), np.zeros(0, "uint16"), np.zeros((0, 2), "int16")
    if count:
        box = np.array([[row[0], row[1], row[2] * row[3], np.hypot(row[2], row[3]) * 5] for row in rows], dtype="float64")  # x, z, area, and half its diagonal in tenths of a metre
        shapes = shapely.simplify(np.asarray(shapes, dtype=object), SIMPLIFY_M)
        # shortcut: a building in several parts keeps its box. osm.read gives each piece its own row, and OS OpenMap Local has none
        raised = np.array([len(row) > 6 for row in rows])  # a part off the ground or with a pointed roof: the game draws those only from outlines
        wanted = np.flatnonzero((shapely.get_type_id(shapes) == POLYGON) & ((shapely.area(shapes) < BOX_FILLS * box[:, 2]) | raised))
        rings, owner = shapely.get_rings(shapes[wanted], return_index=True)
        points, ring = shapely.get_coordinates(rings, return_index=True)
        repeat = np.r_[ring[1:] != ring[:-1], True] if len(ring) else np.zeros(0, bool)  # a ring ends on its first corner again
        points, ring = points[~repeat], ring[~repeat]
        of_ring, of_point = wanted[owner], wanted[owner[ring]]
        steps = np.round(np.column_stack([points[:, 0] - east - box[of_point, 0], north - points[:, 1] - box[of_point, 1]]) * 10)
        corners = np.bincount(ring, minlength=len(rings))
        # anything the format cannot hold, or the game would refuse, keeps its box. The game takes no corner outside the building's box
        unfit = (np.bincount(of_ring, minlength=count) > 255) | (np.bincount(of_point, minlength=count) > MAX_CORNERS)
        unfit[of_ring[corners < 3]] = True
        unfit[of_point[np.hypot(steps[:, 0], steps[:, 1]) > np.minimum(box[of_point, 3] + SLACK, 32000)]] = True
        # past the game's limit, the furthest from the middle keep their boxes: rows come nearest first
        cost = np.where(unfit, 0, np.bincount(of_ring, minlength=count) * 2 + np.bincount(of_point, minlength=count) * 4)
        unfit |= 12 + count + count % 2 + np.cumsum(cost) > MAX_BYTES
        rings_of = np.bincount(of_ring[~unfit[of_ring]], minlength=count).astype("uint8")
        corners_of, offsets = corners[~unfit[of_ring]].astype("uint16"), steps[~unfit[of_point]].astype("int16")
    return (struct.pack("<3I", count, len(corners_of), len(offsets)) + rings_of.tobytes() + b"\0" * (count % 2)
            + corners_of.astype("<u2").tobytes() + offsets.astype("<i2").tobytes())

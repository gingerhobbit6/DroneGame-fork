"""A height for each building from the 1 m lidar inside its own outline, counted a square at a time as the lidar is read."""

import numpy as np
import shapely

BINS = 512  # one a metre: the tallest building in Great Britain is 310 m
ROOF_KEYS = ("roofs", "roof_counts")  # what a square adds to its 20 m results: a code for each building and height, and its pixels


def building_keys(buildings) -> np.ndarray:
    """A number for each building that any pack gives it, as a kept square outlives the pack that read it: the middle of its bounds, to 0.1 m.

    shortcut: two buildings with the same middle share their counts, and only one gets the height: the other takes the 20 m grid's. Add the area to the key if a source stacks buildings."""
    if not len(buildings):
        return np.zeros(0, "int64")
    b = np.nan_to_num(shapely.bounds(buildings))
    return (np.round((b[:, 0] + b[:, 2]) * 5).astype("int64") << 28) | np.round((b[:, 1] + b[:, 3]) * 5).astype("int64")


def count_roofs(dtm: np.ndarray, dsm: np.ndarray, ids: np.ndarray, keys: np.ndarray) -> dict[str, np.ndarray]:
    """How many of a square's 1 m pixels each building has at each whole metre of height. ids holds each pixel's building: 1 for the first of keys, 0 for none."""
    inside = (ids > 0) & np.isfinite(dtm) & np.isfinite(dsm)
    metres = np.clip(np.round((dsm - dtm)[inside]), 0, BINS - 1).astype("int64")
    codes, counts = np.unique(keys[ids[inside] - 1] * BINS + metres, return_counts=True)
    return {"roofs": codes, "roof_counts": counts.astype("uint32")}


def roof_heights(keys: np.ndarray, parts: list[tuple[np.ndarray, np.ndarray]]) -> np.ndarray:
    """Each building's height in metres: the 90th percentile of the lidar inside its outline, as a post's building height is. NaN with no lidar in it."""
    heights = np.full(len(keys), np.nan, "float32")
    parts = [p for p in parts if len(p[0])]
    if not parts or not len(keys):
        return heights
    codes, inverse = np.unique(np.concatenate([p[0] for p in parts]), return_inverse=True)  # a building on two squares has the same code in both
    counts = np.bincount(inverse.ravel(), weights=np.concatenate([p[1] for p in parts]))
    owner = codes // BINS
    first = np.flatnonzero(np.r_[True, owner[1:] != owner[:-1]])
    running = np.cumsum(counts)
    wanted = running[first] - counts[first] + np.maximum(1, np.floor(np.add.reduceat(counts, first) * 0.9))
    metres = codes[np.searchsorted(running, wanted)] % BINS
    order = np.argsort(keys, kind="stable")
    spot = np.clip(np.searchsorted(keys[order], owner[first]), 0, len(keys) - 1)
    match = keys[order][spot] == owner[first]
    heights[order[spot[match]]] = metres[match]
    return heights

"""Buildings as they stand: each one's own height from the lidar inside its outline, and its outline in the pack."""

import gzip
import json
import struct

import numpy as np
import pytest
import shapely

from mapbuild import estonia, features, outlines, packfile, reshape, roofs, terrain
from mapbuild.grid import Window

NO_NAMES = {"DISTNAME": [], "CLASSIFICA": [], "FONTHEIGHT": []}
NO_ROADS = {"CLASSIFICA": np.array([])}


def decode(blob: bytes):
    """The section as the game reads it: rings for each building, each a list of (east, south) corners in metres from the building."""
    count, rings, corners = struct.unpack_from("<3I", blob)
    at = 12 + count + count % 2
    rings_of = np.frombuffer(blob, "u1", count, 12)
    corners_of = np.frombuffer(blob, "<u2", rings, at)
    xy = np.frombuffer(blob, "<i2", 2 * corners, at + 2 * rings).reshape(-1, 2) / 10
    assert len(blob) == at + 2 * rings + 4 * corners
    out, ring, corner = [], 0, 0
    for n in rings_of:
        mine = []
        for size in corners_of[ring:ring + n]:
            mine.append([tuple(p) for p in xy[corner:corner + size]])
            corner += size
        ring += n
        out.append(mine)
    return out


def test_a_building_on_two_squares_has_one_height_from_both():
    keys = np.array([7, 9, 11], "int64")
    code = lambda key, metres: key * roofs.BINS + metres
    west = (np.array([code(9, 10), code(9, 30)]), np.array([70, 5], "uint32"))  # alone, its 90th percentile is 10 m
    east = (np.array([code(9, 30), code(9, 50), code(11, 4)]), np.array([20, 5, 1], "uint32"))  # alone, 50 m
    heights = roofs.roof_heights(keys, [west, east, (np.zeros(0, "int64"), np.zeros(0, "uint32"))])
    assert np.isnan(heights[0]) and heights[1] == 30 and heights[2] == 4
    assert np.isnan(roofs.roof_heights(keys, [])).all()


def test_a_buildings_height_is_what_the_20_m_grid_would_take_from_the_same_pixels():
    rng = np.random.default_rng(7)
    for pixels in (1, 2, 9, 10, 11, 137, 4000):
        values = np.round(rng.gamma(2.0, 9.0, pixels)).astype("float32")  # whole metres above the ground, as count_roofs rounds them
        ids = np.zeros((1, pixels), "int32") + 1
        parts = [roofs.count_roofs(np.zeros((1, half.size), "float32"), half[None, :], ids[:, :half.size], np.array([5], "int64")) for half in np.array_split(values, 3) if half.size]
        mine = roofs.roof_heights(np.array([5], "int64"), [(p["roofs"], p["roof_counts"]) for p in parts])[0]
        assert mine == np.partition(values, int(pixels * 0.9) - 1 if pixels > 1 else 0)[int(pixels * 0.9) - 1 if pixels > 1 else 0]  # reduce_square's own rule


def test_a_buildings_key_does_not_depend_on_the_pack_it_is_read_for():
    tower, hall = shapely.box(529990, 180100, 530010, 180120), shapely.box(530100, 180200, 530140, 180230)
    assert roofs.building_keys(np.array([hall, tower]))[1] == roofs.building_keys(np.array([tower]))[0]
    assert len(set(roofs.building_keys(np.array([hall, tower])))) == 2 and len(roofs.building_keys(np.array([], dtype=object))) == 0


def roofed_fetch(calls, roofs_m):
    """Ground at 5 m everywhere. The surface is 3 m above it, or what roofs_m gives for a box of ground: (west, south, east, north) -> metres."""
    def fetch(service, east, north):
        calls.append((east, north))
        values = np.full((terrain.SQUARE_M, terrain.SQUARE_M), 8.0 if "DSM" in service[1] else 5.0, "float32")
        if "DSM" in service[1]:
            for (west, south, right, top), metres in roofs_m.items():
                r0, r1 = max(north + terrain.SQUARE_M - top, 0), min(north + terrain.SQUARE_M - south, terrain.SQUARE_M)
                c0, c1 = max(west - east, 0), min(right - east, terrain.SQUARE_M)
                if r0 < r1 and c0 < c1:
                    values[r0:r1, c0:c1] = 5 + metres
        return values
    return fetch


def test_british_lidar_gives_each_building_the_height_inside_its_own_outline(tmp_path, monkeypatch):
    window = Window(10000, 20000, 1000)
    tower, hall, outside = (9990, 20100, 10010, 20120), (10100, 20200, 10140, 20230), (10300, 22000, 10320, 22020)
    houses = np.array([shapely.box(*hall), shapely.box(*tower), shapely.box(*outside)])
    calls = []
    monkeypatch.setattr(terrain, "fetch_square", roofed_fetch(calls, {tower: 42, hall: 6}))
    grids = terrain.lidar(window, 1000, houses, lambda _: None, str(tmp_path))
    assert grids["heights"][0] == 6 and grids["heights"][1] == 42  # the tower stands on two squares
    assert np.isnan(grids["heights"][2])  # no lidar reaches it
    middle = window.side // 2
    assert grids["houses"][middle - 5, middle] == 42  # the 20 m grid is made as it was

    calls.clear()
    again = terrain.lidar(window, 1000, houses, lambda _: None, str(tmp_path))
    assert calls == [] and np.array_equal(again["heights"], grids["heights"], equal_nan=True)  # a kept square keeps its roofs

    for name in tmp_path.glob("*.npz"):  # squares kept before buildings had their own heights
        with np.load(name) as saved:
            old = {k: saved[k] for k in terrain.CACHE_KEYS}
        np.savez_compressed(name, **old)
    older = terrain.lidar(window, 1000, houses, lambda _: None, str(tmp_path))
    assert calls == [] and np.isnan(older["heights"]).all() and np.array_equal(older["houses"], grids["houses"], equal_nan=True)

    (tmp_path / "10000_20000.npz").unlink()  # one square fetched afresh beside an old one: the tower is on both
    said = []
    mixed = terrain.lidar(window, 1000, houses, said.append, str(tmp_path))
    assert mixed["heights"][0] == 6 and np.isnan(mixed["heights"][1])  # half a tower is not measured
    assert any("kept before buildings had their own heights" in line for line in said)


def test_buildings_are_listed_nearest_first_with_their_own_heights_and_shapes():
    window = Window(1000, 2000, 100)
    houses = np.array([shapely.box(1060, 2000, 1065, 2005), shapely.box(970, 2000, 975, 2005), shapely.box(1010, 2000, 1015, 2005), shapely.box(1020, 2040, 1025, 2045)])
    bldg = np.zeros((window.side, window.side), "uint8")
    bldg[5, 8] = 11  # the post under the first house
    lists = features.feature_lists(window, houses, np.array([]), np.array([]), NO_ROADS, np.array([]), NO_NAMES, bldg, np.array([np.nan, 310.0, 0.2, np.nan], "float32"))
    assert [row[0] for row in lists["buildings"]] == [12.5, -27.5, 22.5, 62.5]
    assert [row[4] for row in lists["buildings"]] == [1, 310, 8, 11]  # flat by the lidar, the lidar's own, assumed, and the grid's
    assert [shape.bounds[0] for shape in lists["shapes"]] == [1010, 970, 1020, 1060]


def test_an_outline_is_kept_for_a_building_its_box_does_not_fit():
    plain = shapely.box(1000, 2000, 1010, 2020)
    ell = shapely.Polygon([(1100, 2000), (1140, 2000), (1140, 2010), (1110, 2010), (1110, 2040), (1100, 2040)])
    court = shapely.Polygon([(900, 1900), (960, 1900), (960, 1960), (900, 1960)], [[(920, 1920), (940, 1920), (940, 1940), (920, 1940)]])
    parts = shapely.MultiPolygon([shapely.box(0, 0, 10, 10), shapely.box(40, 0, 50, 10)])
    rows = [[5.0, -10.0, 10.0, 20.0, 8, 0.0], [120.0, -20.0, 40.0, 40.0, 30, 0.0], [-70.0, 70.0, 60.0, 60.0, 12, 0.0], [0.0, 0.0, 50.0, 10.0, 8, 0.0]]
    plain_rings, ell_rings, court_rings, parts_rings = decode(outlines.encode(rows, np.array([plain, ell, court, parts], dtype=object), 1000, 2000))
    assert plain_rings == [] and parts_rings == []  # the box is the shape, and a building in parts keeps its box
    # east and south of the row's x and z: the L's first corner is 100 m east of the pack's middle and level with it, so 20 west and 20 south of the row
    assert len(ell_rings) == 1 and set(ell_rings[0]) == {(-20, 20), (20, 20), (20, 10), (-10, 10), (-10, -20), (-20, -20)}
    assert [len(ring) for ring in court_rings] == [4, 4] and (-10, 10) in court_rings[1] and (-30, 30) in court_rings[0]
    assert decode(outlines.encode([], np.array([], dtype=object), 1000, 2000)) == []


def test_an_outline_the_game_would_refuse_keeps_its_box():
    ell = shapely.Polygon([(0, 0), (40, 0), (40, 10), (10, 10), (10, 40), (0, 40)])
    fits, small_box, far_box = [20.0, -20.0, 40.0, 40.0, 8, 0.0], [20.0, -20.0, 30.0, 30.0, 8, 0.0], [5000.0, -20.0, 40.0, 40.0, 8, 0.0]
    shapes = np.array([ell, ell, ell], dtype=object)
    assert [len(rings) for rings in decode(outlines.encode([fits, small_box, far_box], shapes, 0, 0))] == [1, 0, 0]  # no corner outside its box
    wavy = shapely.Polygon([(x, 30 * (x % 2)) for x in range(1100)] + [(1099, 60), (0, 60)])  # more corners than the game takes in one building
    assert decode(outlines.encode([[549.5, -30.0, 1099.0, 60.0, 8, 0.0]], np.array([wavy], dtype=object), 0, 0)) == [[]]


def grids3():
    empty = np.zeros((3, 3), "uint8")
    return packfile.Grids(np.zeros((3, 3), "float32"), empty, empty, empty)


def opened(path):
    """A pack's version, header and sections, unpacked but for its pictures, which are stored as they are."""
    data = path.read_bytes()
    length = struct.unpack("<I", data[6:10])[0]
    header = json.loads(data[10:10 + length])
    raw = {s["name"]: data[10 + length + s["offset"]:10 + length + s["offset"] + s["length"]] for s in header["sections"]}
    return data[5], header, {name: blob if name.startswith("picture") else gzip.decompress(blob) for name, blob in raw.items()}


def sections(path):
    version, _, found = opened(path)
    return version, found


def test_a_pack_carries_its_outlines_and_says_it_is_version_2(tmp_path):
    ell = shapely.Polygon([(0, 0), (40, 0), (40, 10), (10, 10), (10, 40), (0, 40)])
    packfile.write_pack(str(tmp_path / "p.sgmap"), {"east": 0, "north": 0}, grids3(), {"buildings": [[20.0, -20.0, 40.0, 40.0, 9, 0.0]]}, [], shapes=np.array([ell], dtype=object))
    version, found = sections(tmp_path / "p.sgmap")
    assert version == 2 and [len(rings) for rings in decode(found["outlines"])] == [1]
    packfile.write_pack(str(tmp_path / "plain.sgmap"), {}, grids3(), {"buildings": []}, [])
    assert "outlines" not in sections(tmp_path / "plain.sgmap")[1]


def test_buildings_cut_for_size_take_their_outlines_with_them(tmp_path, monkeypatch):
    monkeypatch.setattr(packfile, "MAX_FEATURES", 400)
    ell = lambda x: shapely.Polygon([(x, 0), (x + 40, 0), (x + 40, 10), (x + 10, 10), (x + 10, 40), (x, 40)])
    rows = [[20.0 + 100 * n, -20.0, 40.0, 40.0, 9, 0.0] for n in range(40)]  # nearest the middle first, as feature_lists gives them
    shapes = np.array([ell(100 * n) for n in range(40)], dtype=object)
    packfile.write_pack(str(tmp_path / "p.sgmap"), {"east": 0, "north": 0}, grids3(), {"buildings": rows}, [], lambda _: None, shapes)
    _, found = sections(tmp_path / "p.sgmap")
    kept = json.loads(found["features"])["buildings"]
    rings = decode(found["outlines"])
    assert 0 < len(kept) < 40 and kept == rows[:len(kept)] and len(rings) == len(kept)
    assert all(set(r[0]) == {(-20, 20), (20, 20), (20, 10), (-10, 10), (-10, -20), (-20, -20)} for r in rings)  # each still its own building's


def test_a_wide_building_takes_its_height_from_the_grid_posts_inside_it():
    window = Window(1000, 2000, 100)
    block, small = shapely.box(935, 1935, 1065, 2065), shapely.box(1081, 2081, 1089, 2089)  # 49 posts inside the block, none in the other
    bldg = np.zeros((window.side, window.side), "uint8")
    bldg[2:9, 2:9] = 6
    bldg[2:5, 2:5] = 40  # a tower on 9 of its 49 posts
    bldg[8, 8] = 90  # one mast
    heights = features.grid_heights(window, np.array([block, small]), bldg)
    assert heights[0] == 40 and np.isnan(heights[1])
    lists = features.feature_lists(window, np.array([block]), np.array([]), np.array([]), NO_ROADS, np.array([]), NO_NAMES, bldg)
    assert lists["buildings"][0][4] == 40  # the post under its middle says 6


class OneBuilding:
    """Stands in for the OS OpenMap Local download: one L-shaped building, and nothing else."""

    ell = shapely.Polygon([(960, 1960), (1040, 1960), (1040, 1980), (980, 1980), (980, 2040), (960, 2040)])

    def __init__(self, data_root, window):
        pass

    def read(self, layer, fields=None):
        return np.array([self.ell] if layer == "Building" else [], dtype=object), {f: np.array([]) for f in fields or []}


def old_pack(path, north=2000):
    window = Window(1000, north, 100)
    side = window.side
    bldg = np.zeros((side, side), "uint8")
    bldg[4:7, 4:7] = 12
    grids = packfile.Grids(np.arange(side * side, dtype="float32").reshape(side, side), np.zeros((side, side), "uint8"), bldg, np.where(bldg, 2, 0).astype("uint8"))
    header = {"name": "Old", "east": 1000, "north": north, "half": 100, "cell": 20, "N": side, "tier": "lidar", "credits": {"osmap": "OS"}}
    picture = {"layer": "osmap", "west": 900, "top": 2100, "width": 200, "height": 200, "type": "image/png", "data": b"PICTURE"}
    return packfile.write_pack(str(path), header, grids, {"buildings": [[0, 0, 80, 80, 8, 0]], "lines": [], "roads": [], "names": []}, [picture])


def test_reshaping_a_pack_keeps_its_ground_and_pictures_and_adds_outlines(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(features, "OpenMap", OneBuilding)
    was = old_pack(tmp_path / "old.sgmap")
    before = (tmp_path / "old.sgmap").read_bytes()
    assert reshape.main(["--pack", str(tmp_path / "old.sgmap"), "--data", "unused", "--out", str(tmp_path / "new.sgmap")]) == 0
    version, header, found = opened(tmp_path / "new.sgmap")
    assert version == 2 and header["gridsSha256"] == was["gridsSha256"] and header["name"] == "Old" and header["credits"] == {"osmap": "OS"}
    assert found["picture0"] == b"PICTURE" and header["sections"][-1]["layer"] == "osmap" and header["sections"][-1]["width"] == 200
    assert found["ground"] == opened(tmp_path / "old.sgmap")[2]["ground"]
    assert json.loads(found["features"])["buildings"][0][:5] == [0.0, 0.0, 80.0, 80.0, 12]  # its height from the pack's own grid
    assert [len(ring) for ring in decode(found["outlines"])[0]] == [6]
    assert (tmp_path / "old.sgmap").read_bytes() == before
    assert "the same ground" in capsys.readouterr().out


def test_reshaping_refuses_what_it_cannot_do_safely(tmp_path, monkeypatch):
    monkeypatch.setattr(features, "OpenMap", OneBuilding)
    old_pack(tmp_path / "old.sgmap")
    with pytest.raises(SystemExit):  # writing over the only copy of the lidar heights
        reshape.main(["--pack", str(tmp_path / "old.sgmap"), "--data", "unused", "--out", str(tmp_path / "old.sgmap")])
    old_pack(tmp_path / "estonian.sgmap", north=estonia.FIRST_NORTH + 100)
    with pytest.raises(SystemExit, match="British"):
        reshape.main(["--pack", str(tmp_path / "estonian.sgmap"), "--data", "unused", "--out", str(tmp_path / "new.sgmap")])
    whole = (tmp_path / "old.sgmap").read_bytes()
    for name, damaged in {"cut": whole[:200], "magic": b"NOTMAP" + whole[6:], "header": whole[:6] + struct.pack("<I", 1 << 30) + whole[10:], "json": whole[:10] + b"{" * 40 + whole[50:]}.items():
        (tmp_path / f"{name}.sgmap").write_bytes(damaged)
        with pytest.raises(SystemExit, match="damaged"):
            reshape.main(["--pack", str(tmp_path / f"{name}.sgmap"), "--data", "unused", "--out", str(tmp_path / "new.sgmap")])
    assert not (tmp_path / "new.sgmap").exists()


def test_a_grid_that_unpacks_past_its_size_is_refused():
    with pytest.raises(ValueError, match="size"):
        reshape._unpack(gzip.compress(b"\0" * 1000), 100)
    assert reshape._unpack(gzip.compress(b"abc"), 3) == b"abc"

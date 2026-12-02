"""mapbuild.slim: a smaller copy of a pack that keeps the ground exactly and cuts only what is drawn."""

import json
import os
import struct

import numpy as np
import pytest
import shapely
from rasterio.io import MemoryFile

from mapbuild import outlines, packfile, slim

SIDE = 3


def grids():
    ground = np.arange(SIDE * SIDE, dtype="float32").reshape(SIDE, SIDE)
    small = np.arange(SIDE * SIDE, dtype="uint8").reshape(SIDE, SIDE)
    return packfile.Grids(ground, small, small + 1, small + 2)


def palette_png(width=8, height=6):
    """Like an OS map piece: one band of palette indices, a colour table."""
    with MemoryFile() as memory:
        with memory.open(driver="PNG", width=width, height=height, count=1, dtype="uint8") as png:
            png.write((np.arange(width * height, dtype="uint8") % 2).reshape(1, height, width))
            png.write_colormap(1, {0: (255, 0, 0, 255), 1: (0, 0, 255, 255)})
        return memory.read()


def satellite_jpeg():
    with MemoryFile() as memory:
        with memory.open(driver="JPEG", width=8, height=8, count=3, dtype="uint8") as jpeg:
            jpeg.write(np.full((3, 8, 8), 90, "uint8"))
        return memory.read()


def buildings(count):
    """Nearest the middle first, as the game's own packs are."""
    return [[float(n), float(-n), 4.0, 4.0, 8, 0.0] for n in range(count)]


def make_pack(path, count=10, shaped=True, order=None, with_satellite=True):
    rows = order(buildings(count)) if order else buildings(count)
    shapes = np.array([shapely.Polygon([(0, 0), (4, 0), (4, 1), (1, 1), (1, 4), (0, 4)]) for _ in rows], dtype=object)
    for n, row in enumerate(rows):  # the outline lies on its building, as outlines.encode wants
        shapes[n] = shapely.affinity.translate(shapes[n], 1000 + row[0] - 2, 2000 - row[1] - 2)
    pictures = [{"layer": "osmap", "west": 980, "top": 2020, "width": 40, "height": 30, "type": "image/png", "data": palette_png()}]
    if with_satellite:
        pictures.append({"layer": "satellite", "west": 980, "top": 2020, "width": 40, "height": 40, "type": "image/jpeg", "data": satellite_jpeg()})
    header = {"name": "Test map", "east": 1000, "north": 2000, "half": (SIDE - 1) * 10, "cell": 20, "N": SIDE, "tier": "lidar",
              "credits": {"osmap": "OS", "satellite": "Sentinel", "lidar": "EA"}}
    features = {"buildings": rows, "lines": [[[0, 0], [5, 5]]], "roads": [["Local Road", [[0, 0], [9, 9]]]], "names": [["Town", "Populated Place", "Small", 1.0, 2.0]]}
    return packfile.write_pack(str(path), header, grids(), features, pictures, shapes=shapes if shaped else None)


def sections(path):
    data = path.read_bytes()
    head = json.loads(data[10:10 + struct.unpack("<I", data[6:10])[0]])
    return head, {s["name"]: s for s in head["sections"]}


def run(tmp_path, *args, source="big.sgmap"):
    return slim.main(["--pack", str(tmp_path / source), "--out", str(tmp_path / "small.sgmap"), *args])


def test_the_ground_and_its_fingerprint_are_unchanged(tmp_path):
    big = make_pack(tmp_path / "big.sgmap")
    run(tmp_path)
    head, _ = sections(tmp_path / "small.sgmap")
    assert head["gridsSha256"] == big["gridsSha256"] == packfile.grids_hash(grids())
    _, read, *_ = slim.read_pack(str(tmp_path / "small.sgmap"))
    assert all(np.array_equal(getattr(read, name), getattr(grids(), name)) for name in ("ground", "canopy", "bldg", "cover"))


def test_the_pack_it_is_made_from_is_not_changed(tmp_path):
    make_pack(tmp_path / "big.sgmap")
    before = (tmp_path / "big.sgmap").read_bytes()
    run(tmp_path)
    assert (tmp_path / "big.sgmap").read_bytes() == before


def test_it_will_not_write_over_its_input_even_by_another_spelling(tmp_path):
    make_pack(tmp_path / "big.sgmap")
    before = (tmp_path / "big.sgmap").read_bytes()
    for spelling in (tmp_path / "big.sgmap", tmp_path / "." / "big.sgmap"):
        with pytest.raises(SystemExit, match="must not be the pack itself"):
            slim.main(["--pack", str(tmp_path / "big.sgmap"), "--out", str(spelling)])
    assert (tmp_path / "big.sgmap").read_bytes() == before


def test_the_satellite_goes_and_the_map_becomes_a_smaller_jpeg(tmp_path):
    make_pack(tmp_path / "big.sgmap")
    run(tmp_path)
    head, found = sections(tmp_path / "small.sgmap")
    pieces = [s for s in head["sections"] if s["name"].startswith("picture")]
    assert [p["layer"] for p in pieces] == ["osmap"]
    assert pieces[0]["type"] == "image/jpeg" and (pieces[0]["west"], pieces[0]["top"], pieces[0]["width"], pieces[0]["height"]) == (980, 2020, 40, 30)
    data = (tmp_path / "small.sgmap").read_bytes()
    start = 10 + struct.unpack("<I", data[6:10])[0] + pieces[0]["offset"]
    with MemoryFile(data[start:start + pieces[0]["length"]]) as memory, memory.open() as picture:
        assert (picture.width, picture.height, picture.count) == (4, 3, 3)  # 8 x 6 halved
    assert "satellite" not in head["credits"] and head["credits"]["osmap"] == "OS"


def test_keep_satellite_keeps_the_satellite_picture_and_its_credit(tmp_path):
    make_pack(tmp_path / "big.sgmap")
    run(tmp_path, "--keep-satellite")
    head, found = sections(tmp_path / "small.sgmap")
    layers = [s["layer"] for s in head["sections"] if s["name"].startswith("picture")]
    assert sorted(layers) == ["osmap", "satellite"]
    assert head["credits"]["satellite"] == "Sentinel" and head["credits"]["osmap"] == "OS"


def test_drop_map_keeps_only_the_satellite_picture_and_its_credit(tmp_path):
    big = make_pack(tmp_path / "big.sgmap")
    run(tmp_path, "--keep-satellite", "--drop-map")
    head, _ = sections(tmp_path / "small.sgmap")
    assert [s["layer"] for s in head["sections"] if s["name"].startswith("picture")] == ["satellite"]
    assert "osmap" not in head["credits"] and head["credits"]["satellite"] == "Sentinel"
    assert head["gridsSha256"] == big["gridsSha256"]


def test_drop_map_alone_is_refused_as_it_would_leave_no_picture(tmp_path):
    make_pack(tmp_path / "big.sgmap")
    with pytest.raises(SystemExit, match="needs --keep-satellite"):
        run(tmp_path, "--drop-map")
    assert not (tmp_path / "small.sgmap").exists()


def test_the_palette_colours_survive_the_shrink(tmp_path):
    rgb = slim.to_rgb(palette_png(4, 2))
    assert rgb.shape == (3, 2, 4)
    assert tuple(rgb[:, 0, 0]) == (255, 0, 0) and tuple(rgb[:, 0, 1]) == (0, 0, 255)
    assert slim.shrink(rgb, 2).shape == (3, 1, 2)
    assert slim.shrink(rgb, 1) is rgb


def test_an_odd_sized_picture_still_covers_its_square():
    rgb = np.full((3, 5, 7), 40, "uint8")
    shrunk = slim.shrink(rgb, 2)
    assert shrunk.shape == (3, 3, 4) and (shrunk == 40).all()


def test_buildings_are_cut_to_the_nearest_and_the_rest_stay(tmp_path):
    make_pack(tmp_path / "big.sgmap", count=10)
    run(tmp_path, "--buildings", "4")
    _, _, features, shaped, _ = slim.read_pack(str(tmp_path / "small.sgmap"))
    assert features["buildings"] == buildings(4)
    assert features["roads"] and features["names"] and features["lines"]
    assert struct.unpack("<3I", shaped[:12])[0] == 4


def test_the_outlines_kept_are_those_of_the_buildings_kept(tmp_path):
    make_pack(tmp_path / "big.sgmap", count=9)  # an odd count, which pads the section
    _, _, _, whole, _ = slim.read_pack(str(tmp_path / "big.sgmap"))
    run(tmp_path, "--buildings", "5")
    _, _, _, cut, _ = slim.read_pack(str(tmp_path / "small.sgmap"))
    count, rings, corners = struct.unpack("<3I", cut[:12])
    assert (count, rings, corners) == (5, 5, 30)  # each L-shaped building has one ring of six corners
    assert cut == slim.cut_outlines(whole, 5, 9)


def test_fewer_buildings_than_the_cap_are_all_kept(tmp_path):
    make_pack(tmp_path / "big.sgmap", count=5)
    run(tmp_path)
    _, _, features, shaped, _ = slim.read_pack(str(tmp_path / "small.sgmap"))
    assert len(features["buildings"]) == 5 and struct.unpack("<I", shaped[:4])[0] == 5


def test_a_pack_with_no_outlines_gets_none(tmp_path):
    make_pack(tmp_path / "big.sgmap", shaped=False)
    run(tmp_path, "--buildings", "3")
    _, found = sections(tmp_path / "small.sgmap")
    assert "outlines" not in found


def test_an_old_pack_with_its_buildings_in_survey_order_is_sorted_first(tmp_path):
    make_pack(tmp_path / "big.sgmap", count=10, shaped=False, order=lambda rows: rows[::-1])
    run(tmp_path, "--buildings", "3")
    _, _, features, _, _ = slim.read_pack(str(tmp_path / "small.sgmap"))
    assert features["buildings"] == buildings(3)


def test_outlines_in_the_wrong_order_are_not_guessed_at(tmp_path):
    make_pack(tmp_path / "big.sgmap", count=10, order=lambda rows: rows[::-1])
    with pytest.raises(SystemExit, match="nearest the middle first"):
        run(tmp_path, "--buildings", "3")
    assert not (tmp_path / "small.sgmap").exists()


def test_cutting_outlines_for_other_buildings_is_refused():
    data = outlines.encode([[0, 0, 4, 4, 8, 0]], [shapely.Polygon([(0, 0), (4, 0), (4, 1), (1, 1), (1, 4)])], 0, 0)
    with pytest.raises(ValueError, match="not for these buildings"):
        slim.cut_outlines(data, 1, 2)


def test_a_pack_whose_ground_does_not_match_its_fingerprint_is_refused(tmp_path):
    make_pack(tmp_path / "big.sgmap")
    data = bytearray((tmp_path / "big.sgmap").read_bytes())
    length = struct.unpack("<I", data[6:10])[0]
    head = json.loads(data[10:10 + length])
    head["gridsSha256"] = "0" * 64
    new = json.dumps(head, separators=(",", ":")).encode()
    (tmp_path / "bad.sgmap").write_bytes(bytes(data[:6]) + struct.pack("<I", len(new)) + new + bytes(data[10 + length:]))
    with pytest.raises(SystemExit, match="fingerprint"):
        run(tmp_path, source="bad.sgmap")
    assert not (tmp_path / "small.sgmap").exists()


def test_a_fault_that_changes_the_ground_writes_nothing(tmp_path, monkeypatch):
    make_pack(tmp_path / "big.sgmap")
    real = packfile.write_pack
    monkeypatch.setattr(slim.packfile, "write_pack", lambda *a, **k: {**real(*a, **k), "gridsSha256": "f" * 64})
    with pytest.raises(SystemExit, match="did not come through unchanged"):
        run(tmp_path)
    assert not (tmp_path / "small.sgmap").exists()


@pytest.mark.parametrize("junk", [b"", b"NOTAMAP" * 4, b"SGMAP\x09" + b"\0" * 20])
def test_something_that_is_not_a_pack_is_refused(tmp_path, junk):
    (tmp_path / "junk.sgmap").write_bytes(junk)
    with pytest.raises(SystemExit, match="damaged or is not a map pack"):
        run(tmp_path, source="junk.sgmap")


@pytest.mark.parametrize("args", [["--buildings", "-1"], ["--shrink", "0"], ["--quality", "0"], ["--quality", "101"]])
def test_nonsense_settings_are_refused(tmp_path, args):
    make_pack(tmp_path / "big.sgmap")
    with pytest.raises(SystemExit):
        run(tmp_path, *args)


def test_a_new_name_can_be_given_and_the_header_is_otherwise_kept(tmp_path):
    big = make_pack(tmp_path / "big.sgmap")
    run(tmp_path, "--name", "Somewhere plain")
    head, _ = sections(tmp_path / "small.sgmap")
    assert head["name"] == "Somewhere plain"
    assert {k: head[k] for k in ("east", "north", "half", "N", "tier")} == {k: big[k] for k in ("east", "north", "half", "N", "tier")}


def test_it_reports_the_sizes(tmp_path, capsys):
    make_pack(tmp_path / "big.sgmap")
    run(tmp_path)
    out = capsys.readouterr().out
    assert "MB became" in out and os.path.getsize(tmp_path / "small.sgmap") > 0

"""OpenStreetMap buildings and parts in place of OS blocks: their tags, which block gives way, landmark names and the rows they make."""

import json
from xml.sax.saxutils import quoteattr

import numpy as np
import pytest
import shapely

from mapbuild import features, osm, outlines, reshape
from mapbuild.grid import Window
from test_outlines import NO_NAMES, NO_ROADS, OneBuilding, decode, old_pack, opened

WINDOW = Window(1000, 2000, 100)


class Linear:
    """Stands in for OSTN15, which PROJ may have to fetch: a plain scaling from metres to degrees, the same both ways."""

    def __init__(self, back=False):
        self.back = back

    def transform(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        return (x * 1e5, (y - 50) * 1e5) if self.back else (x / 1e5, y / 1e5 + 50)


TO_DEGREES = Linear()


@pytest.fixture(autouse=True)
def no_grid_files(monkeypatch):
    monkeypatch.setattr(osm, "transformers", lambda: (Linear(), Linear(back=True)))


def osm_file(path, ways, relations=()):
    """An .osm file of closed ways, each (corners on the national grid, tags), and multipolygon relations of (way numbers, tags)."""
    nodes, lines, node = [], [], 0
    for n, (corners, tags) in enumerate(ways, 1):
        refs = []
        for e, north in corners:
            node += 1
            lon, lat = TO_DEGREES.transform(e, north)
            nodes.append(f'<node id="{node}" lat="{lat:.9f}" lon="{lon:.9f}"/>')
            refs.append(node)
        tagged = "".join(f"<tag k={quoteattr(k)} v={quoteattr(v)}/>" for k, v in tags.items())
        lines.append(f'<way id="{n}">' + "".join(f'<nd ref="{r}"/>' for r in refs + refs[:1]) + tagged + "</way>")
    for n, (members, tags) in enumerate(relations, 1):
        tagged = "".join(f"<tag k={quoteattr(k)} v={quoteattr(v)}/>" for k, v in {"type": "multipolygon", **tags}.items())
        lines.append(f'<relation id="{n}">' + "".join(f'<member type="way" ref="{m}" role="outer"/>' for m in members) + tagged + "</relation>")
    path.write_text("<?xml version='1.0' encoding='UTF-8'?>\n<osm version=\"0.6\">" + "".join(nodes + lines) + "</osm>")
    return str(path)


def square(e, n, side):
    return [(e, n), (e + side, n), (e + side, n + side), (e, n + side)]


PALACE = (square(960, 1960, 60), {"building": "yes", "name": "Palace", "wikidata": "Q1"})
TOWER = (square(970, 1970, 12), {"building:part": "yes", "height": "96 m", "roof:shape": "pyramidal", "name": "Tower", "wikidata": "Q2"})
WING = (square(990, 1990, 20), {"building:part": "yes", "building:levels": "4", "building:min_level": "1"})
SHED = (square(1050, 1950, 10), {"building": "shed", "height": "300'", "name": "Not notable"})


def test_tags_become_heights_bases_and_pointed_roofs(tmp_path):
    found = osm.read(osm_file(tmp_path / "a.osm", [PALACE, TOWER, WING, SHED]), WINDOW)
    by_name = {name or f"#{n}": n for n, name in enumerate(found["name"])}
    tower, wing, shed = by_name["Tower"], by_name["#2"], by_name["Not notable"]
    assert found["part"].tolist() == [False, True, True, False]
    assert found["height"][tower] == 96 and found["roof"][tower] == pytest.approx(6, abs=0.1)  # untagged: half its width
    assert found["height"][wing] == 12 and found["base"][wing] == 3 and found["roof"][wing] == 0
    assert np.isnan(found["height"][shed])  # feet are not taken for metres
    assert found["notable"].tolist() == [True, True, False, False]
    assert shapely.area(found["shapes"][tower]) == pytest.approx(144, rel=0.01)


def test_a_building_in_pieces_gives_one_polygon_a_piece_from_the_same_feature(tmp_path):
    ways = [(square(900, 1950, 10), {}), (square(950, 1950, 30), {})]
    found = osm.read(osm_file(tmp_path / "r.osm", ways, [([1, 2], {"building": "yes", "name": "Abbey", "wikipedia": "en:Abbey"})]), WINDOW)
    assert len(found["shapes"]) == 2 and found["source"][0] == found["source"][1]
    assert osm.landmarks(WINDOW, found, 10) == [["Abbey", "Landmark", "", pytest.approx(-35, abs=0.2), pytest.approx(35, abs=0.2)]]  # its larger piece


def test_os_blocks_give_way_where_openstreetmap_maps_them_and_a_building_gives_way_to_its_parts(tmp_path):
    found = osm.read(osm_file(tmp_path / "a.osm", [PALACE, TOWER, WING, SHED]), WINDOW)
    block, lone = shapely.box(955, 1955, 1025, 2025), shapely.box(900, 2050, 920, 2070)  # the palace's OS block, and one OpenStreetMap lacks
    merged = osm.merge(np.array([block, lone], dtype=object), found, np.array([30.0, 7.0]))
    areas = sorted(round(a) for a in shapely.area(merged["shapes"]))
    assert merged["replaced"] == 1 and areas == [100, 144, 400, 400]  # the shed, tower, wing, and the lone block; not the palace outline
    assert merged["heights"][0] == 7 and np.isnan(merged["heights"][-1])  # the block's own height; the shed's is the pack's to decide


def test_landmarks_are_notable_named_nearest_first_and_capped(tmp_path):
    far = (square(1080, 2080, 10), {"building": "yes", "name": "Far", "wikidata": "Q3"})
    found = osm.read(osm_file(tmp_path / "a.osm", [far, PALACE, TOWER, SHED]), WINDOW)
    assert [row[0] for row in osm.landmarks(WINDOW, found, 10)] == ["Palace", "Tower", "Far"]  # the palace's middle is nearest the pack's
    assert [row[0] for row in osm.landmarks(WINDOW, found, 1)] == ["Palace"]
    assert osm.landmarks(WINDOW, found, 0) == []


def test_a_raised_part_is_a_row_of_eight_and_always_has_its_outline(tmp_path):
    shapes = np.array([shapely.box(1000, 2000, 1012, 2012), shapely.box(1020, 2000, 1030, 2010), shapely.box(1040, 2000, 1050, 2010)], dtype=object)
    parts = {"base": np.array([0.0, 30.0, 0.0]), "roof": np.array([6.0, 0.0, 0.0])}
    bldg = np.zeros((WINDOW.side, WINDOW.side), "uint8")
    lists = features.feature_lists(WINDOW, shapes, np.array([]), np.array([]), NO_ROADS, np.array([]), NO_NAMES, bldg, np.array([96.0, 12.0, 9.0]), parts,
                                   [["Tower", "Landmark", "", 6.0, -6.0]])
    rows = lists["buildings"]
    assert [(row[4], row[6:]) for row in rows] == [(96, [0.0, 6.0]), (12, [0, 0.0]), (9, [])]  # a base past its top is a slip
    assert lists["names"] == [["Tower", "Landmark", "", 6.0, -6.0]]
    assert [len(r) for r in decode(outlines.encode(rows, lists["shapes"], 1000, 2000))] == [1, 1, 0]  # square, but raised: the game needs the outline


def test_outlines_past_the_games_limit_leave_the_furthest_as_boxes(monkeypatch):
    ell = lambda x: shapely.Polygon([(x, 0), (x + 40, 0), (x + 40, 10), (x + 10, 10), (x + 10, 40), (x, 40)])
    rows = [[20.0 + 100 * n, -20.0, 40.0, 40.0, 9, 0.0] for n in range(10)]
    monkeypatch.setattr(outlines, "MAX_BYTES", 12 + 10 + 4 * (2 + 6 * 4))  # room for four
    assert [len(r) for r in decode(outlines.encode(rows, np.array([ell(100 * n) for n in range(10)], dtype=object), 0, 0))] == [1] * 4 + [0] * 6


def test_only_openstreetmap_files_reach_gdal(tmp_path):
    (tmp_path / "x.osm.pbf").write_bytes(b"<osm></osm>")
    (tmp_path / "x.osm").write_text("<VRTDataset/>")
    for name in ("x.osm.pbf", "x.osm"):
        with pytest.raises(SystemExit, match="not OpenStreetMap"):
            osm.read(str(tmp_path / name), WINDOW)


def test_reshaping_with_openstreetmap_credits_it_and_draws_its_buildings(tmp_path, monkeypatch):
    monkeypatch.setattr(features, "OpenMap", OneBuilding)
    old_pack(tmp_path / "old.sgmap")
    hall = [(960, 1960), (1040, 1960), (1040, 1980), (960, 1980)]  # the L-shaped block's foot, more than half of it
    source = osm_file(tmp_path / "london.osm", [(hall, {"building": "yes", "height": "40", "name": "Hall", "wikidata": "Q9"}),
                                                (square(960, 2020, 20), {"building": "yes"})])
    assert reshape.main(["--pack", str(tmp_path / "old.sgmap"), "--data", "unused", "--out", str(tmp_path / "new.sgmap"), "--osm", source]) == 0
    _, header, found = opened(tmp_path / "new.sgmap")
    lists = json.loads(found["features"])
    assert header["credits"] == {"osmap": "OS", "osm": osm.CREDIT}
    assert sorted(row[4] for row in lists["buildings"]) == [12, 40]  # the L-shaped OS block gave way; the untagged one takes the grid's
    assert lists["names"] == [["Hall", "Landmark", "", pytest.approx(0, abs=0.2), pytest.approx(30, abs=0.2)]]

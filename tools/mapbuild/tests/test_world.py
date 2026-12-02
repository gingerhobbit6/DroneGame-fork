"""World packs: the middle as latitude and longitude, UTM with the zone in the easting, and OpenStreetMap and WorldCover read into
the shapes and classes the rest of the build takes."""

import numpy as np
import pytest
import shapely

from mapbuild import copernicus, world

IVANPAH = (35.557, -115.468)


def test_the_middle_is_read_as_latitude_and_longitude_in_the_north_only():
    assert world.parse_centre("35.557,-115.468") == IVANPAH
    assert world.parse_centre("SU 22 66") is None
    with pytest.raises(SystemExit):
        world.parse_centre("-12.5,130.8")


def test_the_window_is_on_its_utm_zone_with_a_whole_km_middle():
    window, zone = world.window_at(*IVANPAH, 27000)
    assert zone == 11 and world.utm_crs(zone) == 32611
    assert window.east % 1000 == 0 and window.north % 1000 == 0
    assert 600_000 < window.east < 700_000 and 3_900_000 < window.north < 4_000_000


def test_tiles_are_named_for_any_hemisphere():
    assert copernicus.tile_name(35, -116) == "Copernicus_DSM_COG_10_N35_00_W116_00_DEM"
    assert copernicus.tile_name(-1, 5) == "Copernicus_DSM_COG_10_S01_00_E005_00_DEM"
    window, zone = world.window_at(*IVANPAH, 27000)
    assert "Copernicus_DSM_COG_10_N35_00_W116_00_DEM" in copernicus.tiles(window, world.utm_crs(zone))
    assert world.worldcover_tiles((-115.8, 35.3, -115.1, 35.8)) == ["N33W117"]  # 3 degree tiles: W117 runs to 114 W
    assert world.worldcover_tiles((-114.5, 35.3, -113.5, 36.2)) == ["N33W117", "N33W114", "N36W117", "N36W114"]


def test_the_query_asks_for_what_the_game_draws_in_the_box():
    query = world.overpass_query((-115.8, 35.3, -115.1, 35.8))
    assert "(35.30000,-115.80000,35.80000,-115.10000)" in query
    for wanted in ('way["building"]', 'way["power"="line"]', 'node["place"', 'way["natural"="wood"]', "out geom"):
        assert wanted in query


def test_an_openstreetmap_answer_becomes_shapes_on_the_grid():
    square = [{"lat": 35.55, "lon": -115.47}, {"lat": 35.55, "lon": -115.469}, {"lat": 35.551, "lon": -115.469}, {"lat": 35.551, "lon": -115.47}, {"lat": 35.55, "lon": -115.47}]
    found = {"elements": [
        {"type": "way", "tags": {"building": "yes"}, "geometry": square},
        {"type": "way", "tags": {"highway": "motorway"}, "geometry": square[:2]},
        {"type": "way", "tags": {"highway": "footway"}, "geometry": square[:2]},  # not drawn
        {"type": "way", "tags": {"power": "line"}, "geometry": square[:3]},
        {"type": "node", "tags": {"place": "town", "name": "Primm"}, "lat": 35.61, "lon": -115.39},
        {"type": "way", "tags": {"building": "yes"}, "geometry": square[:3]},  # not closed: left out
    ]}
    shapes = world.osm_shapes(found, 32611)
    assert len(shapes["houses"]) == 1 and shapes["houses"][0].area > 5000  # about 90 m by 110 m
    assert list(shapes["road_class"]) == ["Motorway"] and len(shapes["power"]) == 1
    assert list(shapes["name"]) == ["Primm"] and list(shapes["size"]) == ["Large"]
    assert isinstance(shapes["names"][0], shapely.Point)
    empty = world.osm_shapes({"elements": []}, 32611)
    assert len(empty["houses"]) == 0 and empty["houses"].dtype == object


def test_worldcover_woods_and_water_fill_only_open_ground():
    cover = np.array([[0, 0, 2, 0]], "uint8")
    classes = np.array([[10, 80, 10, 60]], "uint8")
    assert world.lay_cover(cover, classes).tolist() == [[1, 4, 2, 0]]


def test_pictures_move_onto_the_eastings_that_carry_the_zone():
    assert world.shifted([{"west": 640000, "top": 3960000}], 11) == [{"west": 11_640_000, "top": 3960000}]

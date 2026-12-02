"""Three photographic EO/IR studies with explicitly representative enclosures."""

from apache_primitives import box, cylinder, tube
from equipment_observation_support import aperture, bolt, rig, sunshade


def director(materials, root, scale=1):
    head = rig(materials, root)
    cylinder("Pan flange", (0, 0, 0), (0, 0, .065 * scale), .095 * scale,
             materials["dark"], vertices=40, parent=head)
    cylinder("Pan drive housing", (0, 0, .065 * scale), (0, 0, .22 * scale),
             .085 * scale, materials["paint"], vertices=40, parent=head)
    box("Vertical director", (0, 0, .28 * scale), (.12 * scale, .15 * scale, .23 * scale),
        materials["paint"], .013, head)
    cylinder("Tilt spindle", (-.24 * scale, 0, .31 * scale), (.24 * scale, 0, .31 * scale),
             .055 * scale, materials["metal"], vertices=24, parent=head)
    for side in (-1, 1):
        for z in (.2, .25, .3, .35):
            box(f"Director vent {side} {z}", (side * .061 * scale, .035 * scale, z * scale),
                (.002, .06 * scale, .005), materials["seam"], .001, head)
    return head


def pod(name, x, z, width, length, radius, materials, head):
    box(f"{name} weather housing", (x, .03, z), (width, length, width),
        materials["paint"], width * .075, head)
    box(f"{name} rear cover", (x, .03 + length / 2, z), (width * .93, .017, width * .93),
        materials["panel"], .008, head)
    front = .03 - length / 2
    aperture(name, x, front - .012, z, radius, materials, head)
    sunshade(f"{name} sunshield", x, -.025, z + .009, width * 1.12, length * 1.15,
             width * 1.08, materials["paint"], head)
    for dx in (-width * .4, width * .4):
        for dz in (-width * .4, width * .4):
            bolt(f"{name} face screw", x + dx, front - .003, z + dz, materials["metal"], head)
    tube(f"{name} external cable", [(x, .03 + length / 2 + .02, z),
         (x, .1 + length / 2, z - .12), (x * .25, .15, .13)], .006, materials["rubber"], head)


def build_camera(materials, root):
    """Generic dual EO/IR director inspired by the modular Jaegar exterior."""
    head = director(materials, root)
    pod("Thermal channel", -.195, .32, .21, .38, .073, materials, head)
    pod("Visible channel", .185, .32, .18, .36, .052, materials, head)
    box("Upper service plate", (0, 0, .43), (.13, .17, .025), materials["panel"], .005, head)
    return {}


def build_camera_s(materials, root):
    """Boson-sized core inside an illustrative compact outdoor pan/tilt unit."""
    head = rig(materials, root)
    cylinder("Compact pan motor", (0, 0, 0), (0, 0, .075), .045,
             materials["dark"], vertices=32, parent=head)
    box("Mount saddle", (0, 0, .083), (.13, .08, .018), materials["paint"], .004, head)
    for side in (-1, 1):
        box(f"Yoke cheek {side}", (side * .063, 0, .123), (.012, .07, .09),
            materials["paint"], .004, head)
        cylinder(f"Tilt bearing {side}", (side * .058, 0, .135), (side * .075, 0, .135),
                 .018, materials["metal"], vertices=20, parent=head)
    box("Representative sealed camera housing", (0, .015, .14), (.105, .145, .09),
        materials["paint"], .009, head)
    box("Rear core service cover", (0, .092, .14), (.083, .012, .072),
        materials["panel"], .004, head)
    # The bare Boson core is tiny. The environmental enclosure is not a FLIR product.
    cylinder("36 mm lens stepped barrel", (0, -.052, .14), (0, -.077, .14), .024,
             materials["dark"], vertices=40, parent=head)
    aperture("Boson 36 mm", 0, -.078, .14, .024, materials, head, .012)
    sunshade("Small camera sunshield", 0, .006, .142, .12, .185, .115, materials["paint"], head)
    for x in (-.039, .039):
        for z in (.11, .17):
            bolt("Housing screw", x, -.06, z, materials["metal"], head, .002)
    tube("Camera cable loop", [(0, .105, .14), (.035, .14, .1), (.03, .09, .03),
                              (0, .03, 0)], .0035, materials["rubber"], head)
    return {}


def build_camera_l(materials, root):
    """Ophir-sized 268 mm front assembly in a Jaegar-like large dual director."""
    head = director(materials, root, 1.35)
    pod("MWIR 80-1200 channel", -.27, .43, .32, .62, .134, materials, head)
    pod("Long-range visible channel", .25, .43, .235, .57, .078, materials, head)
    cylinder("Through-shaft top cap", (0, 0, .54), (0, 0, .57), .065,
             materials["dark"], vertices=32, parent=head)
    for x in (-.38, -.16):
        box("Thermal housing latch", (x, .28, .43), (.024, .022, .07),
            materials["metal"], .004, head)
    return {}

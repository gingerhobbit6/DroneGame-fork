"""Closed, nonfunctional ground display equipment for small interceptors.

Photographed airframes retain their original exterior geometry. Cases and the
four-canister Mark I stand are explicitly representative, not surveyed hardware.
Metres, Blender Z up and -Y forward. No engineering internals are represented.
"""

import math

import bpy

from apache_primitives import box, cylinder, tube
from interceptor_airframes import build_p1sun, build_sting


def pivot(name, parent, location=(0, 0, 0)):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = location
    return obj


def equipment(root, height):
    return (pivot("equipment_mount", root),
            pivot("equipment_head", root, (0, 0, height)))


def case(m, parent, centre=(0, 0, .15), size=(.95, .73, .30)):
    x, y, z = centre
    width, depth, height = size
    box("Closed protective transit case", centre, size, m["dark"], .035, parent)
    box("Case lid", (x, y, z + height * .4),
        (width + .012, depth + .012, height * .22), m["panel"], .025, parent)
    for side in (-1, 1):
        for offset in (-.28, .28):
            box("Case corner reinforcement", (x + side * width * .47, y + offset * depth, z),
                (.055, .11, height * .80), m["rubber"], .008, parent)
        for offset in (-.26, .26):
            box("Closed case latch", (x + offset * width, y + side * (depth / 2 + .01), z + .04),
                (.065, .025, .09), m["metal"], .006, parent)
        tube("Case carrying handle", [(x + side * (width / 2 + .01), y - .09, z),
                                      (x + side * (width / 2 + .055), y - .09, z),
                                      (x + side * (width / 2 + .055), y + .09, z),
                                      (x + side * (width / 2 + .01), y + .09, z)],
             .014, m["rubber"], parent)


def _parked(m, root, builder, p1=False):
    support, head = equipment(root, .32)
    case(m, support)
    case(m, support, (.78, .28, .13), (.42, .38, .26))
    box("Unmarked deployment pad", (0, 0, -.008), (.82, .65, .015), m["rubber"], .005, head)
    cylinder("Representative transport cradle", (0, 0, -.001), (0, 0, .075),
             .052, m["rubber"], 24, parent=head)
    # The public photographs show upright axial quads, not horizontal FPV quads.
    airframe = pivot("Parked interceptor", head, (0, 0, .42 if p1 else .365))
    airframe.rotation_euler.x = -math.pi / 2
    builder(m, airframe)
    if p1:
        # Pale rectangular panels visible in the July 2026 Border Guard photograph.
        for side in (-1, 1):
            box("P1-SUN pale body panel", (side * .0715, -.12, 0),
                (.0015, .18, .065), m["foam"], .001, airframe)
    return {}


def build_interceptor(m, root):
    return _parked(m, root, build_sting)


def build_interceptor_p1(m, root):
    return _parked(m, root, build_p1sun, p1=True)


def build_missile_s(m, root):
    """Representative closed four-canister arrangement, official quantity only."""
    support, head = equipment(root, 1.18)
    for index in range(3):
        a = math.tau * index / 3 + math.pi / 2
        foot = (.70 * math.cos(a), .70 * math.sin(a), .035)
        cylinder("Tripod outer leg", foot, (0, 0, .96), .029, m["metal"], 20, parent=support)
        cylinder("Leg brace", (foot[0] * .65, foot[1] * .65, .35),
                 (0, 0, .40), .014, m["metal"], 16, parent=support)
        box("Rubber foot", foot, (.12, .12, .035), m["rubber"], .009, support)
    cylinder("Short azimuth pedestal", (0, 0, .83), (0, 0, 1.18),
             .065, m["paint"], 32, parent=support)
    box("Closed pan unit", (0, 0, .06), (.24, .22, .12), m["paint"], .018, head)
    frame = pivot("Fixed display elevation", head, (0, 0, .17))
    frame.rotation_euler.x = -.43
    box("Closed cradle exterior", (0, .08, 0), (.48, .40, .13), m["metal"], .015, frame)
    for x in (-.105, .105):
        for z in (.10, .30):
            cylinder("Closed missile canister", (x, -.43, z), (x, .36, z),
                     .082, m["paint"], 32, parent=frame)
            for y in (-.431, .361):
                cylinder("Opaque canister cap", (x, y - .006, z), (x, y + .006, z),
                         .084, m["rubber"], 32, parent=frame)
            for y in (-.21, .18):
                cylinder("Exterior canister band", (x, y - .012, z), (x, y + .012, z),
                         .085, m["metal"], 32, parent=frame)
    case(m, support, (.57, .38, .15), (.42, .32, .3))
    return {}

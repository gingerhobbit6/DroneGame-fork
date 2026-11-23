"""Original visible wheels, curved wing lips and hand tools for the Wolf pickup."""

import math

import bpy

from apache_primitives import box, cylinder, mesh, tube
from boxer_parts import bolt, flat_caps, ring, section, side_plate


def wheel(name, location, side, mats, root):
    """Narrow 7.50 R16 appearance, five-lug steel rim and generic original tread."""
    pivot = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent, pivot.location = root, location
    pivot["axis"] = "x"
    profile = [(-.084, .205), (-.104, .224), (-.111, .282),
               (-.104, .347), (-.079, .389), (-.055, .396),
               (.055, .396), (.079, .389), (.104, .347),
               (.111, .282), (.104, .224), (.084, .205)]
    ring("Rounded narrow off-road tyre", profile, mats["rubber"], pivot)
    verts, faces = [], []
    for i in range(44):
        for lane in (-1, 1):
            start, angle = len(verts), i * math.tau / 44
            for radius in (.391, .404):
                for x, da in [(lane * .006, -.045), (lane * .079, -.015),
                              (lane * .079, .064), (lane * .006, .034)]:
                    verts.append((x, radius * math.sin(angle + da),
                                  radius * math.cos(angle + da)))
            faces.extend(tuple(start + i for i in f) for f in
                         [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
                          (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    mesh("Original chevron tyre tread", verts, faces, mats["rubber"], parent=pivot)
    x = side * .112
    ring("Painted rolled steel rim edge", [(x, .204), (x + side * .009, .215),
         (x + side * .018, .210), (x + side * .015, .196)], mats["panel"], pivot)
    flat_caps(cylinder("Closed dished steel wheel", (x - side * .012, 0, 0),
              (x + side * .010, 0, 0), .199, mats["paint"], vertices=48, parent=pivot))
    flat_caps(cylinder("Shallow wheel dish", (x + side * .008, 0, 0),
              (x + side * .023, 0, 0), .135, mats["panel"], vertices=40, parent=pivot))
    for i in range(10):
        a = math.tau * i / 10
        y, z = .166 * math.sin(a), .166 * math.cos(a)
        flat_caps(cylinder("Dark shallow rim aperture", (x + side * .011, y, z),
                  (x + side * .013, y, z), .014, mats["dark"], vertices=16, parent=pivot))
    cylinder("Closed wheel centre", (x + side * .019, 0, 0),
             (x + side * .054, 0, 0), .055, mats["panel"], vertices=24, parent=pivot)
    for i in range(5):
        a = math.tau * i / 5
        y, z = .091 * math.sin(a), .091 * math.cos(a)
        cylinder("Five-lug steel wheel nut", (x + side * .021, y, z),
                 (x + side * .041, y, z), .015, mats["metal"], vertices=6, parent=pivot)
    ring("Subtle moulded sidewall line", [(side * .110, .288),
         (side * .113, .291), (side * .110, .294)], mats["rubber"], pivot)
    return pivot


def arch_curve(y, width=.47, height=.48, steps=32):
    """A rounded squared-off Defender wheel opening, from rear to front."""
    return [(y + width * math.cos(i * math.pi / steps),
             .405 + height * math.sin(i * math.pi / steps) ** .58)
            for i in range(steps + 1)]


def body_wheel_panel(name, side, y, limits, top, mats, root):
    start, end = limits
    outline = [(start, top), (end, top), (end, .54), (y + .49, .54)]
    outline += arch_curve(y, .49, .49)
    outline += [(y - .49, .54), (start, .54)]
    side_plate(name, side * .795, .070, outline, mats["paint"], root, .025)
    # A slightly different inner curve prevents coplanar arch/body surfaces.
    inside = arch_curve(y, .475, .470)
    outside = arch_curve(y, .55, .555)
    section(name + " flared lip", [[(side * x, yy, zz) for yy, zz in
            outside + list(reversed(inside))] for x in (.817, .895)],
            mats["paint"], root, .025)


def disc(name, centre, radius, mat, root, rear=False):
    x, y, z = centre
    sign = 1 if rear else -1
    return flat_caps(cylinder(name, (x, y, z), (x, y + sign * .012, z),
                              radius, mat, vertices=40, parent=root))


def bonnet_tools(m, root):
    """Two photographed ordinary hand-tool silhouettes, with closed straps."""
    for x in (-.32, .30):
        cylinder("Wooden hand-tool handle", (x, -1.92, 1.302),
                 (x, -1.06, 1.338), .017, m["wood"], vertices=16, parent=root)
        for y in (-1.72, -1.20):
            z = 1.302 + (y + 1.92) * .042
            tube("Tool retaining strap", [(x - .025, y, z - .02),
                 (x - .025, y, z + .03), (x + .025, y, z + .03),
                 (x + .025, y, z - .02)], .007, m["dark"], root)
            box("Tool strap foot", (x, y, z - .026), (.09, .055, .018),
                m["panel"], .005, root)
    outline = [(.18, -.98, 1.328), (.42, -.98, 1.328),
               (.41, -.77, 1.336), (.19, -.77, 1.336)]
    section("Closed shovel-head silhouette", [outline,
            [(x, y, z + .025) for x, y, z in outline]], m["dark"], root, .018)
    box("Axe-head exterior silhouette", (-.32, -1.00, 1.342),
        (.24, .095, .045), m["dark"], .016, root)


def body_fixings(m, root):
    for side in (-1, 1):
        for y in (.49, .84, 1.19, 1.54, 1.89, 2.12):
            bolt("Bed upper rail fixing", (side * .837, y, 1.225),
                 (side, 0, 0), m["panel"], root, .006)
        for z in (.60, .73, .86, .99, 1.12):
            bolt("Rear corner small fixing", (side * .836, 2.13, z),
                 (side, 0, 0), m["panel"], root, .005)

"""Closed cosmetic VAMTAC parts and a fixed Rapid Ranger exterior study."""

import math

from apache_primitives import box, cylinder, tube
from boxer_parts import bolt, face_plate, flat_caps, section, side_plate
from patria_parts import wheel


def tactical_wheel(name, centre, side, radius, half_width, mats, root):
    """Reuse original generic tread, scaled to the photographed tyre envelope."""
    pivot = wheel(name, centre, side, mats, root)
    pivot.scale = (half_width / .204, radius / .642, radius / .642)
    pivot["axis"] = "x"
    return pivot


def arch(name, side, x, y, z, radius, width, mats, root):
    """A visible closed mudguard strip, with an empty wheel opening."""
    angles = [i * math.pi / 24 for i in range(25)]
    outline = [(y + (radius + width) * math.cos(a),
                z + (radius + width) * math.sin(a)) for a in angles]
    outline += [(y + radius * math.cos(a), z + radius * math.sin(a))
                for a in reversed(angles)]
    return side_plate(name, side * x, .08, outline, mats["panel"], root, .008)


def disc(name, x, y, z, radius, mat, root, depth=.012):
    return flat_caps(cylinder(name, (x, y + depth, z), (x, y, z),
                              radius, mat, vertices=40, parent=root))


def ranger_head(mats, root):
    """Photograph-based fixed exterior, with sealed decorative canister ends."""
    cylinder("Fixed roof mounting plinth", (0, .10, 2.21), (0, .10, 2.34),
             .57, mats["panel"], vertices=64, parent=root)
    cylinder("Mounting ring seam", (0, .10, 2.335), (0, .10, 2.355),
             .52, mats["seam"], vertices=64, parent=root)
    # Broad U-shaped visible cradle, not an invented solid box beneath the head.
    outline = [(-.59, 2.94), (-.59, 2.62), (-.31, 2.34), (.31, 2.34),
               (.59, 2.62), (.59, 2.94), (.37, 2.94), (.37, 2.66),
               (.21, 2.52), (-.21, 2.52), (-.37, 2.66), (-.37, 2.94)]
    section("Broad visible U cradle", [[(x, y, z) for x, z in outline]
            for y in (-.32, .25)], mats["paint"], root, .018)
    box("Closed central head pedestal", (0, .04, 2.78), (.23, .28, .54),
        mats["panel"], .025, root)
    head = [(-.29, 2.91), (.29, 2.91), (.31, 3.43), (.20, 3.56),
            (-.20, 3.56), (-.31, 3.43)]
    section("Faceted fixed sensor housing", [[(x, y, z) for x, z in head]
            for y in (-.33, .16)], mats["paint"], root, .022)
    face_plate("Sensor face panel", [(x * .95, -.346, 3.23 + (z - 3.23) * .95)
               for x, z in head], (0, .018, 0), mats["panel"], root)
    for x, z, r, material in [(-.14, 3.40, .074, "dark"),
                              (.14, 3.39, .078, "lens"),
                              (.12, 3.16, .104, "lens")]:
        disc("Optic sealed bezel", x, -.378, z, r + .018, mats["metal"], root)
        disc("Flat decorative optic", x, -.390, z, r, mats[material], root)
    box("Closed rectangular sensor cover", (-.15, -.375, 3.16),
        (.12, .025, .19), mats["dark"], .03, root)
    for side in (-1, 1):
        flat_caps(cylinder("Closed housing side cap", (side * .29, -.01, 3.28),
                 (side * .35, -.01, 3.28), .17, mats["panel"],
                 vertices=40, parent=root))
        box("Cradle upper corner enclosure", (side * .49, -.035, 2.87),
            (.23, .54, .27), mats["panel"], .022, root)
        box("Canister carrier beam", (side * .88, .12, 2.68),
            (.56, 1.28, .09), mats["panel"], .014, root)
        cylinder("External closed side mount", (side * .50, .10, 2.73),
                 (side * .91, .10, 2.73), .12, mats["paint"],
                 vertices=24, parent=root)
        for x in (side * .75, side * 1.04):
            # A static shallow elevation reads like the public display photograph.
            def point(y):
                return (x, y, 2.85 - .12 * y)
            cylinder("Sealed cosmetic canister", point(-.67), point(.89),
                     .115, mats["paint"], vertices=32, parent=root)
            for y in (-.63, -.24, .48, .85):
                cylinder("Canister exterior band", point(y - .026), point(y + .026),
                         .126, mats["panel"], vertices=32, parent=root)
            flat_caps(cylinder("Closed front protective cap", point(-.700), point(-.674),
                               .118, mats["dark"], vertices=32, parent=root))
            for a in (0, 2.094, 4.189):
                px = x + .059 * math.sin(a)
                pz = point(-.704)[2] + .059 * math.cos(a)
                disc("Shallow cap moulding", px, -.707, pz, .023,
                     mats["seam"], root, .004)
            box("Canister rear closure", (x, .91, point(.91)[2]),
                (.18, .035, .18), mats["panel"], .04, root)
        for y in (-.19, .48):
            box("External support saddle", (side * .89, y, 2.735),
                (.52, .055, .10), mats["metal"], .01, root)
        box("Small exterior caution plate", (side * .48, -.315, 2.88),
            (.07, .009, .032), mats["warning"], .002, root)
        for z in (2.69, 2.98):
            bolt("Visible cover fixing", (side * .50, -.332, z),
                 (0, -1, 0), mats["metal"], root, .009)
    tube("Short external loom silhouette", [(-.11, .17, 2.85), (-.20, .34, 2.70),
         (-.11, .36, 2.56), (.15, .16, 2.45)], .018, mats["rubber"], root)

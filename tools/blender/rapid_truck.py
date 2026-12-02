"""Photographic MAN-style four-wheel carrier for the RFDEW exterior study.

Cab and wheel artwork reuse the frozen Sky Sabre study. This shorter chassis
is an original approximation of the MOD demonstrator, not surveyed vehicle CAD.
"""

from apache_primitives import box, cylinder, sphere, tube
from hilux_parts import material
from skysabre_parts import road_wheel, side_solid
from skysabre_vehicle import _cab


def truck_materials(mats):
    result = dict(mats)
    result["lamp"] = material("RFDEW pale headlamp", (.55, .60, .59), .25, .12)
    result["amber"] = material("RFDEW amber lens", (.58, .18, .018), .35)
    result["pale"] = material("RFDEW off-white equipment paint", (.65, .68, .66), .64, .02)
    result["pale_edge"] = material("RFDEW pale panel edge", (.48, .52, .50), .70, .02)
    result["label"] = material("RFDEW blank safety label", (.63, .47, .035), .77)
    return result


def build_carrier(mats, root):
    """Return four direct-root X-axis pivots, with fixed closed body panels."""
    previous = set(root.children)
    _cab(mats, root)
    # The cab is translated as a complete assembly; its tyre/step clearances
    # are preserved by applying the same offset to the front axle.
    for obj in set(root.children) - previous:
        obj.location.y += 1.20
    for side in (-1, 1):
        box("MAN-style short chassis rail", (side * .61, .10, 1.00), (.18, 6.96, .25),
            mats["dark"], bevel=.02, parent=root)
    box("RFDEW flat load platform", (0, 1.28, 1.47), (2.46, 4.66, .18),
        mats["panel"], bevel=.025, parent=root)
    for side in (-1, 1):
        box("Flatbed outer rail", (side * 1.23, 1.28, 1.48), (.07, 4.72, .18),
            mats["paint"], bevel=.012, parent=root)
        for y in (-2.20, 2.40):
            outline = [(y - .73, .92), (y - .61, 1.30), (y - .39, 1.40),
                       (y + .40, 1.40), (y + .64, 1.19), (y + .73, .90)]
            inside = [(yy, zz - .09) for yy, zz in reversed(outline)]
            side_solid("RFDEW angular wheel mudguard", outline + inside,
                       side * 1.12, .43, mats["panel"], root, .012)
        box("Closed side storage cabinet", (side * .94, .20, .91), (.51, 1.75, .67),
            mats["paint"], bevel=.035, parent=root)
        for y in (-.28, .39):
            box("Storage cabinet seam", (side * 1.199, y, .94), (.008, .012, .55),
                mats["seam"], bevel=.002, parent=root)
            box("Storage cabinet handle", (side * 1.211, y + .12, .97), (.023, .12, .035),
                mats["dark"], bevel=.006, parent=root)
        box("Rear mudflap", (side * 1.10, 3.16, .65), (.46, .035, .60),
            mats["rubber"], bevel=.008, parent=root)
        tube("Rear side access grip", [(side * 1.27, 3.18, 1.40),
             (side * 1.27, 3.49, 1.40), (side * 1.27, 3.49, 1.06)],
             .023, mats["metal"], root)
    for y in (-2.20, 2.40):
        cylinder("Closed RFDEW carrier axle", (-1.12, y, .63), (1.12, y, .63),
                 .105, mats["dark"], vertices=16, parent=root)
        sphere("Closed RFDEW axle cover", (0, y, .63), (.24, .20, .18),
               mats["dark"], parent=root, segments=16, rings=8)
    _rear(mats, root)
    return {f"wheel_{axle}{suffix}": road_wheel(f"wheel_{axle}{suffix}", side, y, mats, root)
            for axle, y in (("f", -2.20), ("r", 2.40))
            for side, suffix in ((-1, "l"), (1, "r"))}


def _rear(mats, root):
    box("Rear closed bumper", (0, 3.61, .82), (2.32, .16, .16),
        mats["panel"], bevel=.02, parent=root)
    box("Rear blank number plate", (0, 3.705, 1.13), (.42, .02, .12),
        mats["dark"], bevel=.008, parent=root)
    for side in (-1, 1):
        box("Rear lighting housing", (side * .91, 3.64, 1.14), (.53, .14, .19),
            mats["dark"], bevel=.015, parent=root)
        for x, mat in ((.78, mats["amber"]), (1.00, mats["marking_red"])):
            box("Rear coloured lamp lens", (side * x, 3.718, 1.14), (.18, .015, .14),
                mat, bevel=.009, parent=root)
        box("Rear reflective panel", (side * .91, 3.71, .83), (.53, .018, .19),
            mats["label"], bevel=.005, parent=root)
        for offset in (-.16, .06):
            strip = box("Rear red reflective stripe", (side * .91 + offset, 3.722, .83),
                        (.09, .006, .18), mats["marking_red"], bevel=.002, parent=root)
            strip.rotation_euler.y = -.35

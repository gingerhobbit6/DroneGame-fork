"""Photo-led British Army Foxhound patrol exterior, closed and unarmed.

The Army's published 5.32 x 2.10 x 2.35 m dimensions guide the body scale.
Mirrors add width. Original cosmetic geometry uses metres, nose -Y, Z up.
This is an approximate game exterior, without surveyed or internal geometry.
"""

import math

from mathutils import Vector

from apache_primitives import box, tube
from foxhound_parts import (fender, flat_cylinder, hull, panel, round_lamp,
                            side_panel, side_x, wheel)

FRONT_AXLE, REAR_AXLE = -1.66, 1.68
WHEEL_HEIGHT = .54 * math.cos(.007)


def _body(mats, root):
    hull("Foxhound closed lower hull silhouette", [
        (-2.30, .36, .38, .59, .66, .57, .75),
        (2.37, .36, .38, .59, .66, .57, .75)], mats["dark"], root)
    hull("Foxhound angular patrol crew pod", [
        (-.98, .72, 1.10, 1.03, 1.38, side_x(1.70), 1.70),
        (-.46, .62, .72, 1.03, 1.38, .91, 2.30),
        (.65, .62, .72, 1.03, 1.38, .91, 2.30),
        (1.15, .65, .99, 1.03, 1.38, .91, 2.30),
        (1.38, .72, 1.22, 1.03, 1.38, .91, 2.30),
        (2.40, .72, 1.22, 1.03, 1.38, .91, 2.30),
        (2.50, .72, 1.32, 1.03, 1.38, .91, 2.24)], mats["paint"], root)
    hull("Foxhound sloping angular bonnet", [
        (-2.52, .70, .72, .73, 1.43, .73, 1.48),
        (-2.28, .93, .84, .96, 1.46, .96, 1.515),
        (-2.23, .95, 1.17, .96, 1.47, .96, 1.523),
        (-1.02, .95, 1.17, .96, 1.62, .94, 1.70)], mats["paint"], root)
    for side in (-1, 1):
        for y in (FRONT_AXLE, REAR_AXLE):
            fender(side, y, mats, root)
        tube("Foxhound lower body edge", [(side * .62, -.46, .73),
             (side * .62, .65, .73), (side * .65, 1.15, 1.0)], .009, mats["panel"], root)
        # A closed axle silhouette connects the wheel visually, with no mechanism.
        for y in (FRONT_AXLE, REAR_AXLE):
            flat_cylinder("Foxhound opaque axle cover", (0, y, WHEEL_HEIGHT),
                          (side * .85, y, WHEEL_HEIGHT), .073, mats["dark"], root)
    return None


def _glazing(mats, root):
    normal = Vector((0, -.60, .52)).normalized()

    def front_point(x, z, stand):
        return tuple(Vector((x, -.98 + (z - 1.70) * .52 / .60, z)) + normal * stand)

    for side in (-1, 1):
        outline = [(side * .038, 1.755), (side * .866, 1.755),
                   (side * .805, 2.230), (side * .038, 2.230)]
        panel("Foxhound split windscreen surround", [front_point(x, z, .014) for x, z in outline],
              normal, .018, mats["rubber"], root)
        glass = [(side * .070, 1.787), (side * .829, 1.787),
                 (side * .775, 2.198), (side * .070, 2.198)]
        panel("Foxhound opaque armoured windscreen", [front_point(x, z, .019) for x, z in glass],
              normal, .010, mats["glass"], root)
        tube("Foxhound windscreen wiper", [front_point(side * .11, 1.785, .029),
             front_point(side * .28, 1.84, .029), front_point(side * .70, 1.84, .029)],
             .008, mats["dark"], root)
        for x, z in outline:
            point = Vector(front_point(x, z, .012))
            flat_cylinder("Foxhound window-frame fixing", tuple(point), tuple(point + normal * .010),
                          .009, mats["metal"], root, 8)
        outline = [(-.62, 1.785), (.37, 1.785), (.37, 2.215), (-.265, 2.215)]
        side_panel("Foxhound side window surround", side, outline, mats["rubber"], root, .014, .018)
        side_panel("Foxhound side observation glass", side,
                   [(-.555, 1.818), (.335, 1.818), (.335, 2.18), (-.25, 2.18)],
                   mats["glass"], root, .019, .010)
        tube("Foxhound door mirror support", [(side * .982, -.58, 1.81),
             (side * 1.13, -.65, 1.81), (side * 1.13, -.65, 1.96)], .018, mats["dark"], root)
        box("Foxhound tall black mirror shell", (side * 1.13, -.65, 1.96),
            (.10, .16, .30), mats["dark"], bevel=.035, parent=root)
        box("Foxhound opaque mirror face", (side * 1.13, -.562, 1.96),
            (.076, .009, .258), mats["metal"], bevel=.025, parent=root)


def _nose(mats, root):
    panel("Foxhound opaque trapezoidal radiator face", [(-.63, -2.532, .79),
          (.63, -2.532, .79), (.695, -2.532, 1.435), (-.695, -2.532, 1.435)],
          (0, -1, 0), .018, mats["dark"], root)
    for index in range(13):
        z = .81 + index * .050
        half_width = .635 + (z - .79) * .10
        box("Foxhound broad horizontal grille louvre", (0, -2.547, z),
            (half_width * 2, .035, .022), mats["panel"], bevel=.003, parent=root)
    box("Foxhound narrow front bumper", (0, -2.545, .657), (1.90, .22, .15),
        mats["panel"], bevel=.020, parent=root)
    box("Foxhound blank front registration plate", (0, -2.657, .658),
        (.42, .006, .095), mats["dark"], bevel=.002, parent=root)
    for side in (-1, 1):
        normal = Vector((side * .245, -.23, 0)).normalized()
        cheek = [(side * .73, -2.525, .80), (side * .96, -2.28, .80),
                 (side * .96, -2.28, 1.48), (side * .73, -2.525, 1.48)]
        panel("Foxhound angled headlamp cheek", cheek, normal, .024, mats["paint"], root)
        centre = Vector((side * .845, -2.4025, 1.075)) + normal * .007
        round_lamp("Foxhound round headlamp", centre, normal, mats, root)
        box("Foxhound front hood corner cover", (side * .66, -2.22, 1.574),
            (.18, .15, .13), mats["panel"], bevel=.008, parent=root)
        box("Foxhound bonnet opaque side grille", (side * .964, -1.72, 1.355),
            (.018, .66, .19), mats["dark"], bevel=.003, parent=root)
        for i in range(14):
            box("Foxhound bonnet side grille slat", (side * .977, -2.025 + i * .047, 1.355),
                (.012, .009, .176), mats["panel"], bevel=.002, parent=root)
        tube("Foxhound bonnet shut line", [(side * .82, y, 1.525 + (y + 2.23) * .177 / 1.21)
             for y in (-2.20, -1.08)], .0035, mats["seam"], root)
        for y in (-1.35, -1.95):
            z = 1.523 + (y + 2.23) * .177 / 1.21
            tube("Foxhound bonnet handle", [(side * .55, y - .045, z),
                 (side * .55, y - .045, z + .026),
                 (side * .55, y + .045, z + .026),
                 (side * .55, y + .045, z + .013)], .008, mats["dark"], root)


def _sides_roof(mats, root):
    for side in (-1, 1):
        # Photographed side skin features are shallow cosmetic relief only.
        side_panel("Foxhound rear side pressed panel", side,
                   [(.61, 1.47), (1.66, 1.47), (1.66, 2.185), (.61, 2.185)],
                   mats["panel"], root)
        normal = Vector((side, 0, .12 / .92)).normalized()
        for row in range(3):
            z = 1.60 + row * .18
            for column in range(9):
                y = .68 + column * .115
                p = Vector((side * side_x(z), y, z)) + normal * .006
                flat_cylinder("Foxhound shallow panel pressing", tuple(p), tuple(p + normal * .012),
                              .037, mats["paint"], root, 24)
        for y in (.58, 1.73, 2.32):
            points = [(side * (side_x(z) + .0015), y, z) for z in (1.47, 2.22)]
            tube("Foxhound pod panel seam", points, .003, mats["seam"], root)
        box("Foxhound access step tread", (side * .805, -.05, .696),
            (.40, .72, .045), mats["panel"], bevel=.008, parent=root)
        for y in (-.37, .27):
            tube("Foxhound external step support", [(side * .66, y, .80),
                 (side * .99, y, .80), (side * .99, y, .70)], .016, mats["panel"], root)
        side_panel("Foxhound side amber reflector", side,
                   [(-.68, 1.48), (-.56, 1.48), (-.56, 1.55), (-.68, 1.55)],
                   mats["warning"], root, .016, .016)
    # The visible commander-side front entry is closed; the opposite window is fixed.
    seam = [(-.77, 1.42), (.48, 1.42), (.48, 2.24), (-.28, 2.24), (-.77, 1.72)]
    tube("Foxhound closed left front door seal",
         [(-side_x(z) - .0025, y, z) for y, z in seam + seam[:1]], .004, mats["seam"], root)
    tube("Foxhound closed door handle", [(-1.0014, .13, 1.63), (-1.038, .13, 1.63),
         (-1.038, .31, 1.63), (-1.0014, .31, 1.63)], .012, mats["dark"], root)
    for y in (-.35, .23):
        box("Foxhound external door hinge", (-1.021, y, 1.47),
            (.027, .11, .037), mats["panel"], bevel=.004, parent=root)
    for y in (.25, 1.47):
        box("Foxhound closed roof hatch seal", (0, y, 2.303),
            (.79, .86, .020), mats["rubber"], bevel=.07, parent=root)
        box("Foxhound closed roof hatch", (0, y, 2.316),
            (.75, .82, .025), mats["paint"], bevel=.065, parent=root)
        for x in (-.22, .22):
            tube("Foxhound hatch grab handle", [(x, y - .09, 2.323),
                 (x, y - .09, 2.342), (x, y + .09, 2.342),
                 (x, y + .09, 2.323)], .008, mats["panel"], root)


def _rear(mats, root):
    for side in (-1, 1):
        points = [(side * .035, 2.512, 1.375), (side * .87, 2.512, 1.375),
                  (side * .85, 2.512, 2.16), (side * .035, 2.512, 2.16)]
        panel("Foxhound closed rear door", points, (0, 1, 0), .022, mats["panel"], root)
        for z in (1.50, 2.02):
            box("Foxhound rear door hinge cover", (side * .862, 2.530, z),
                (.072, .044, .052), mats["paint"], bevel=.008, parent=root)
        tube("Foxhound rear door handle", [(side * .16, 2.515, 1.71),
             (side * .16, 2.562, 1.71), (side * .16, 2.562, 1.86),
             (side * .16, 2.515, 1.86)], .012, mats["dark"], root)
        box("Foxhound rear lamp surround", (side * .965, 2.49, 1.53),
            (.12, .10, .25), mats["dark"], bevel=.016, parent=root)
        for z, mat in [(1.60, "marking_red"), (1.49, "warning")]:
            box("Foxhound rear lamp lens", (side * .965, 2.547, z),
                (.086, .014, .073), mats[mat], bevel=.015, parent=root)
    box("Foxhound rear access step", (0, 2.54, 1.02), (1.35, .24, .075),
        mats["panel"], bevel=.012, parent=root)
    for x in (-.50, .50):
        box("Foxhound rear step closed bracket", (x, 2.49, 1.165),
            (.06, .08, .35), mats["panel"], bevel=.006, parent=root)
    box("Foxhound blank rear registration plate", (0, 2.507, 1.36),
        (.42, .018, .095), mats["dark"], bevel=.003, parent=root)


def build_foxhound(mats, root):
    """Create a closed patrol vehicle and four independent local-X wheel pivots."""
    _body(mats, root)
    _glazing(mats, root)
    _nose(mats, root)
    _sides_roof(mats, root)
    _rear(mats, root)
    moving = {}
    for front, y in [(True, FRONT_AXLE), (False, REAR_AXLE)]:
        for side, suffix in [(-1, "l"), (1, "r")]:
            key = f"wheel_{'f' if front else 'r'}{suffix}"
            moving[key] = wheel(key, (side * .85, y, WHEEL_HEIGHT), side, mats, root)
    root["configuration"] = "British Army patrol exterior, closed hatches, unarmed game study"
    root["nominal_body_dimensions_m"] = [5.32, 2.10, 2.35]
    return moving

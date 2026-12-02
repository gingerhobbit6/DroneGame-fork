"""Original exterior study of the photographed VAMTAC ST5 Rapid Ranger fit.

Metres, nose -Y, Z up. Mounted equipment is fixed cosmetic geometry.
The carrier envelope is estimated from the UROVESA public display photograph.
"""

import math

from apache_primitives import box, cylinder, tube
from boxer_parts import bolt, face_plate, section, side_plate
from rapid_ranger_parts import arch, disc, ranger_head, tactical_wheel


def _body(m, root):
    box("Closed narrow underbody", (0, -.05, .68), (1.44, 4.65, .37),
        m["dark"], .12, root)
    for x in (-.55, .55):
        box("Visible frame rail", (x, 0, .47), (.12, 4.50, .18),
            m["dark"], .025, root)
    # Hood has a low frontal edge and rises towards the wide two-pane windscreen.
    section("VAMTAC low sloping bonnet", [
        [(-.96, -2.48, 1.14), (.96, -2.48, 1.14), (.97, -2.48, 1.44),
         (.82, -2.48, 1.51), (-.82, -2.48, 1.51), (-.97, -2.48, 1.44)],
        [(-1.04, -.97, 1.13), (1.04, -.97, 1.13), (1.04, -.97, 1.55),
         (.83, -.97, 1.65), (-.83, -.97, 1.65), (-1.04, -.97, 1.55)]],
        m["paint"], root, .025)
    cabin_outline = [(-.97, .81), (1.12, .81), (1.12, 2.22),
                     (-.57, 2.22), (-.97, 1.58)]
    section("Four-door protected cabin", [[(x, y, z) for y, z in cabin_outline]
            for x in (-.99, .99)], m["paint"], root, .025)
    # Sloping rear quarter follows the manufacturer's ST5 display, not a pickup bed.
    rear = [(1.10, 1.15), (2.47, 1.15), (2.47, 1.56),
            (1.45, 2.19), (1.10, 2.19)]
    section("Closed sloping rear body", [[(x, y, z) for y, z in rear]
            for x in (-.98, .98)], m["paint"], root, .018)
    for s in (-1, 1):
        for y in (-1.73, 1.61):
            # Join the arch to the body, while retaining a genuinely empty tyre well.
            outline = [(y - .70, 1.18), (y + .70, 1.18), (y + .70, .49)]
            outline += [(y + .545 * math.cos(i * math.pi / 24),
                         .49 + .545 * math.sin(i * math.pi / 24)) for i in range(25)]
            outline += [(y - .70, .49)]
            side_plate("Body-connected wheel-well panel", s * .99, .18,
                       outline, m["paint"], root, .008)
            arch("Distinct wheel arch lip", s, 1.06, y, .49, .535, .048, m, root)
        box("Sill beneath doors", (s * 1.015, .05, .79),
            (.10, 2.14, .14), m["panel"], .02, root)
        for y in (-.72, .16, .98):
            cylinder("Side step bracket", (s * .98, y, .79),
                     (s * 1.21, y, .62), .028, m["panel"], parent=root)
        tube("Two-door step rail", [(s * 1.02, -.86, .63),
             (s * 1.24, -.86, .63), (s * 1.24, 1.03, .63),
             (s * 1.02, 1.03, .63)], .033, m["panel"], root)
        box("Rear rubber mud flap", (s * .99, 2.18, .46),
            (.36, .025, .42), m["rubber"], .004, root)
    box("Rear bumper", (0, 2.52, .83), (2.15, .18, .15), m["panel"], .025, root)
    box("Front lower bumper", (0, -2.60, .93), (2.17, .21, .20),
        m["panel"], .025, root)
    box("Front lower body closure", (0, -2.47, 1.07), (1.91, .13, .30),
        m["paint"], .025, root)
    box("Rear body-to-bumper closure", (0, 2.43, 1.01), (1.80, .12, .35),
        m["paint"], .025, root)
    for x in (-.58, .58):
        for y in (-2.45, 2.35):
            box("Short bumper-to-chassis bracket", (x, y, .81),
                (.13, .50, .14), m["dark"], .014, root)


def _cabin_details(m, root):
    # Front panels are on the windscreen slope; a shallow solid skin avoids coplanarity.
    for s in (-1, 1):
        points = [(s * .06, -.936, 1.66), (s * .91, -.936, 1.66),
                  (s * .91, -.623, 2.16), (s * .06, -.623, 2.16)]
        face_plate("Windscreen rubber surround", points, (0, .016, 0),
                   m["rubber"], root, .025)
        points = [(s * .09, -.932, 1.69), (s * .88, -.932, 1.69),
                  (s * .88, -.647, 2.135), (s * .09, -.647, 2.135)]
        face_plate("Flat windscreen glazing", points, (0, .007, 0),
                   m["glass"], root, .02)
        tube("External windscreen wiper", [(s * .18, -.654, 2.15),
             (s * .51, -.728, 2.03), (s * .76, -.787, 1.94)],
             .012, m["dark"], root)
        for y0, y1 in [(-.88, .12), (.18, 1.04)]:
            outline = [(y0, .86), (y1, .86), (y1, 2.15),
                       (max(y0, -.54), 2.15), (y0, 1.59)]
            side_plate("Door closed seam", s * 1.008, .018, outline,
                       m["seam"], root, .012)
            inset = [(y0 + .025, .89), (y1 - .025, .89), (y1 - .025, 2.12),
                     (max(y0 + .025, -.51), 2.12), (y0 + .025, 1.59)]
            side_plate("Closed flat armoured door", s * 1.020, .015, inset,
                       m["paint"], root, .008)
            wy0, wy1 = max(y0 + .12, -.45), y1 - .10
            window = [(wy0, 1.67), (wy1, 1.67), (wy1, 2.06), (wy0, 2.06)]
            side_plate("Door window gasket", s * 1.036, .014, window,
                       m["rubber"], root, .016)
            side_plate("Small flat door window", s * 1.047, .009,
                       [(wy0 + .025, 1.695), (wy1 - .025, 1.695),
                        (wy1 - .025, 2.035), (wy0 + .025, 2.035)],
                       m["glass"], root, .012)
            box("Horizontal door handle", (s * 1.054, y1 - .14, 1.45),
                (.035, .18, .037), m["dark"], .008, root)
            for z in (1.02, 1.52):
                box("Door hinge cover", (s * 1.05, y0 + .055, z),
                    (.03, .045, .11), m["panel"], .006, root)
        tube("Mirror support arm", [(s * 1.03, -.78, 1.64),
             (s * 1.32, -.78, 1.64), (s * 1.32, -.75, 1.94)],
             .018, m["panel"], root)
        box("Tall mirror casing", (s * 1.33, -.73, 1.91),
            (.16, .09, .33), m["dark"], .035, root)
        box("Mirror glass", (s * 1.33, -.677, 1.91),
            (.12, .008, .28), m["glass"], .02, root)
        cylinder("Rear side filler surround", (s * .98, 1.21, 1.30),
                 (s * 1.02, 1.21, 1.30), .08, m["dark"], parent=root)
        for y in (-.85, -.4, .1, .6, 1.0):
            bolt("Visible sill fixing", (s * 1.075, y, .79),
                 (s, 0, 0), m["metal"], root, .009)
    cylinder("Photographed snorkel tube", (-1.07, -1.01, 1.45),
             (-1.07, -1.01, 2.24), .067, m["panel"], parent=root)
    cylinder("Snorkel mushroom cap", (-1.07, -1.01, 2.23),
             (-1.07, -1.01, 2.30), .12, m["paint"],
             radius2=.08, vertices=32, parent=root)
    box("Roof hatch closed seam", (0, .78, 2.239), (.76, .56, .022),
        m["seam"], .04, root)
    box("Roof hatch lid", (0, .78, 2.257), (.71, .51, .025),
        m["paint"], .035, root)


def _front_and_rear(m, root):
    box("Dark radiator face", (0, -2.499, 1.30), (1.18, .022, .28),
        m["dark"], .04, root)
    for x in (-.52, -.26, 0, .26, .52):
        box("Radiator grille bar", (x, -2.519, 1.30), (.025, .022, .23),
            m["panel"], .006, root)
    for s in (-1, 1):
        box("Protected headlamp recess", (s * .81, -2.501, 1.26),
            (.40, .032, .23), m["dark"], .025, root)
        for x in (s * .70, s * .85):
            disc("Sealed round headlamp", x, -2.529, 1.28, .056,
                 m["metal"], root)
        disc("Amber front marker", s * .97, -2.531, 1.28, .038,
             m["warning"], root)
        for z in (1.19, 1.25, 1.31, 1.37):
            tube("Fine headlamp guard", [(s * .61, -2.55, z),
                 (s * 1.02, -2.55, z)], .005, m["panel"], root)
        for x in (.65, .76, .87, .98):
            tube("Lamp guard vertical", [(s * x, -2.552, 1.17),
                 (s * x, -2.552, 1.39)], .005, m["panel"], root)
        tube("Front protective hoop", [(s * .65, -2.72, .85),
             (s * .79, -2.72, 1.27), (s * .52, -2.72, 1.55),
             (0, -2.72, 1.55)], .042, m["panel"], root)
        box("Rear red sealed lamp", (s * .77, 2.489, 1.30),
            (.12, .022, .18), m["marking_red"], .018, root)
        box("Side amber lamp", (s * 1.068, -.86, 1.42),
            (.015, .09, .048), m["warning"], .01, root)
        for y in (-1.59, -1.28):
            tube("Bonnet shallow grab handle", [(s * .59, y, 1.55),
                 (s * .59, y, 1.68), (s * .42, y, 1.68),
                 (s * .42, y, 1.55)], .012, m["panel"], root)
    slope = .14 / 1.51
    hood_z = lambda y: 1.51 + (y + 2.48) * slope
    vent = box("Hood vent recess", (0, -1.25, hood_z(-1.25) + .008),
               (.68, .30, .024), m["dark"], .01, root)
    vent.rotation_euler.x = math.atan(slope)
    for i in range(8):
        y = -1.37 + i * .035
        slat = box("Hood vent shallow slat", (0, y, hood_z(y) + .022),
                   (.64, .014, .010), m["panel"], .003, root)
        slat.rotation_euler.x = math.atan(slope)
    tube("Front guard crossbar", [(-.78, -2.72, 1.17), (.78, -2.72, 1.17)],
         .033, m["panel"], root)
    box("Closed front winch fairlead", (0, -2.726, .95), (.40, .055, .11),
        m["dark"], .035, root)


def build(mats, root):
    """Return four local-X wheel pivots; the photographed roof fit stays fixed."""
    _body(mats, root)
    _cabin_details(mats, root)
    _front_and_rear(mats, root)
    ranger_head(mats, root)
    wheels = {}
    for side, suffix in [(-1, "l"), (1, "r")]:
        for y, axle in [(-1.73, "f"), (1.61, "r")]:
            name = "wheel_" + axle + suffix
            wheels[name] = tactical_wheel(name, (side * .97, y, .49),
                                          side, .488, .175, mats, root)
    return wheels

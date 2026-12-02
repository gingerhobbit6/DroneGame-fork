"""Original closed exterior of AV's photographed December 2025 LOCUST JLTV.

Two-door Oshkosh utility carrier, nose -Y, metres, ground Z=0. The covered
equipment is static and decorative. Unseen rear details remain approximate.
"""

import math

from apache_primitives import box, cylinder, tube
from boxer_parts import bolt, face_plate, flat_caps, section, side_plate
from rapid_ranger_parts import arch, disc, tactical_wheel


def _carrier(m, root):
    box("Closed JLTV underbody", (0, 0, .73), (1.47, 4.60, .43),
        m["dark"], .16, root)
    for x in (-.61, .61):
        box("Visible chassis beam", (x, .1, .51), (.13, 4.76, .18),
            m["dark"], .035, root)
    hood = [
        [(-1.04, -2.63, 1.03), (1.04, -2.63, 1.03), (1.08, -2.63, 1.49),
         (.94, -2.63, 1.64), (-.94, -2.63, 1.64), (-1.08, -2.63, 1.49)],
        [(-1.05, -2.32, 1.20), (1.05, -2.32, 1.20), (1.08, -2.32, 1.53),
         (.94, -2.32, 1.67), (-.94, -2.32, 1.67), (-1.08, -2.32, 1.53)],
        [(-1.07, -.98, 1.20), (1.07, -.98, 1.20), (1.08, -.98, 1.68),
         (.94, -.98, 1.80), (-.94, -.98, 1.80), (-1.08, -.98, 1.68)]]
    section("Broad rounded JLTV bonnet", hood, m["paint"], root, .075)
    profile = [(-.99, .78), (.64, .78), (.64, 2.38),
               (-.43, 2.38), (-1.00, 1.72)]
    section("Two-door armoured cab", [[(x, y, z) for y, z in profile]
            for x in (-1.045, 1.045)], m["paint"], root, .035)
    box("Flat rear equipment deck", (0, 1.66, 1.32), (2.22, 2.12, .17),
        m["paint"], .035, root)
    box("Rear narrow chassis closure", (0, 1.65, .99), (1.50, 2.02, .48),
        m["panel"], .035, root)
    for s in (-1, 1):
        for y in (-1.77, 1.77):
            arch("Wide JLTV wheel arch", s, 1.105, y, .571, .622, .065, m, root)
        box("Rear wheel upper mudguard", (s * .98, 1.77, 1.27),
            (.40, 1.45, .09), m["paint"], .04, root)
        box("Rear mud flap", (s * 1.015, 2.43, .57),
            (.40, .035, .49), m["rubber"], .008, root)
        tube("JLTV lower cab step", [(s * 1.05, -.76, .81),
             (s * 1.25, -.60, .56), (s * 1.25, .44, .56),
             (s * 1.05, .54, .81)], .033, m["panel"], root)
        box("Cab step tread", (s * 1.18, -.07, .57),
            (.19, .96, .043), m["panel"], .012, root)
        for y in (-.47, -.25, -.03, .19, .41):
            box("Step anti-slip line", (s * 1.18, y, .596),
                (.16, .016, .008), m["dark"], .002, root)
    box("Rear bumper bar", (0, 2.76, .85), (2.14, .18, .20),
        m["panel"], .035, root)
    box("Central front bumper", (0, -2.76, .90), (1.12, .22, .19),
        m["dark"], .05, root)


def _windows_and_doors(m, root):
    for s in (-1, 1):
        frame = [(s * .08, -.941, 1.82), (s * .94, -.941, 1.82),
                 (s * .88, -.503, 2.32), (s * .08, -.503, 2.32)]
        face_plate("Heavy windscreen surround", frame, (0, .022, 0),
                   m["panel"], root, .035)
        glass = [(s * .14, -.914, 1.88), (s * .85, -.914, 1.88),
                 (s * .82, -.539, 2.27), (s * .14, -.539, 2.27)]
        face_plate("JLTV dark flat windscreen", glass, (0, .009, 0),
                   m["glass"], root, .02)
        tube("Windscreen wiper", [(s * .79, -.938, 1.88),
             (s * .46, -.72, 2.10), (s * .20, -.65, 2.20)],
             .014, m["dark"], root)
        outline = [(-.91, .87), (.56, .87), (.56, 2.30),
                   (-.41, 2.30), (-.91, 1.70)]
        side_plate("Armoured door deep seam", s * 1.065, .025, outline,
                   m["seam"], root, .018)
        side_plate("Closed JLTV angular door", s * 1.084, .021,
                   [(-.86, .92), (.51, .92), (.51, 2.25),
                    (-.38, 2.25), (-.86, 1.69)], m["paint"], root, .018)
        window = [(-.72, 1.77), (.35, 1.77), (.35, 2.18),
                  (-.33, 2.18), (-.72, 1.84)]
        side_plate("Door window thick gasket", s * 1.108, .028, window,
                   m["panel"], root, .025)
        side_plate("Door window flat pane", s * 1.128, .010,
                   [(-.64, 1.82), (.29, 1.82), (.29, 2.13),
                    (-.30, 2.13), (-.64, 1.86)], m["glass"], root, .02)
        box("JLTV door handle", (s * 1.12, .34, 1.42),
            (.05, .23, .043), m["dark"], .012, root)
        for z in (1.01, 1.68):
            box("Armoured hinge cover", (s * 1.115, -.82, z),
                (.06, .08, .14), m["panel"], .012, root)
        for y, z in [(-.81, 1.12), (-.81, 1.49), (-.34, 2.23),
                     (.11, 2.23), (.47, 2.08), (.47, 1.57), (.47, 1.03),
                     (.12, .96), (-.30, .96), (-.68, .96)]:
            bolt("Door perimeter fastener", (s * 1.116, y, z),
                 (s, 0, 0), m["metal"], root, .012)
        tube("Long mirror arm", [(s * 1.12, -.73, 1.83),
             (s * 1.46, -.73, 1.83), (s * 1.46, -.42, 1.83)],
             .021, m["panel"], root)
        box("JLTV mirror outer casing", (s * 1.46, -.39, 1.99),
            (.20, .12, .38), m["dark"], .04, root)
        box("Mirror reflective face", (s * 1.46, -.32, 1.99),
            (.16, .012, .32), m["glass"], .025, root)
    # Prominent external intake on the photographed near-side front corner.
    flat_caps(cylinder("Circular intake outer cover", (1.04, -1.02, 1.77),
              (1.19, -1.02, 1.77), .21, m["dark"], vertices=40, parent=root))
    box("Raised intake cap", (1.10, -.98, 2.09), (.27, .31, .23),
        m["dark"], .05, root)
    box("Roof shallow hatch", (0, .05, 2.405), (.71, .65, .035),
        m["panel"], .045, root)


def _lighting_and_grille(m, root):
    for s in (-1, 1):
        box("Tall black JLTV grille half", (s * .30, -2.661, 1.32),
            (.52, .025, .49), m["dark"], .055, root)
        for i in range(16):
            box("Fine radiator horizontal line", (s * .30, -2.680, 1.105 + i * .027),
                (.45, .006, .005), m["seam"], .001, root)
        box("Raised front bumper corner", (s * .91, -2.67, 1.02),
            (.43, .26, .29), m["paint"], .07, root)
        box("Angled light housing", (s * .86, -2.662, 1.42),
            (.35, .027, .21), m["dark"], .045, root)
        disc("Large headlight reflector", s * .77, -2.686, 1.42,
             .065, m["metal"], root)
        disc("Small headlight reflector", s * .94, -2.686, 1.45,
             .044, m["metal"], root)
        disc("Lower blackout light", s * .86, -2.689, 1.19,
             .047, m["dark"], root)
        box("Bonnet amber side marker", (s * 1.093, -1.42, 1.58),
            (.018, .13, .052), m["warning"], .009, root)
        box("Rear lamp dark surround", (s * .94, 2.705, 1.09),
            (.22, .04, .22), m["dark"], .024, root)
        box("Rear sealed red lamp", (s * .94, 2.731, 1.10),
            (.14, .018, .13), m["marking_red"], .018, root)
        tube("Bonnet lifting eye silhouette", [(s * .72, -1.30, 1.78),
             (s * .72, -1.30, 1.87), (s * .60, -1.30, 1.87),
             (s * .60, -1.30, 1.78)], .016, m["dark"], root)
    box("Central grille pillar", (0, -2.691, 1.34), (.055, .044, .52),
        m["panel"], .01, root)
    box("Front grille top badge plate", (0, -2.697, 1.54),
        (.22, .013, .08), m["panel"], .008, root)
    box("Closed winch exterior", (0, -2.882, .88), (.49, .09, .15),
        m["dark"], .04, root)


def _covered_sensor(name, centre, side, m, root):
    """Flat covered exterior on a simple fixed support, as in the AV photograph."""
    x, y, z = centre
    cylinder(name + " pedestal", (x, y, z - .38), (x, y, z - .04),
             .055, m["panel"], parent=root)
    tube(name + " external bracket", [(x - .12, y, z - .28),
         (x - .14, y, z + .05), (x + .14, y, z + .05),
         (x + .12, y, z - .28)], .025, m["panel"], root)
    panel = box(name + " closed rectangular cover", (x, y, z + .08),
                (.42, .11, .48), m["paint"], .055, root)
    panel.rotation_euler.z = side
    for dx in (-.15, .15):
        bx = x + math.cos(side) * dx + math.sin(side) * .055
        by = y + math.sin(side) * dx - math.cos(side) * .055
        bolt(name + " cover fixing", (bx, by, z + .10),
             (math.sin(side), -math.cos(side), 0), m["panel"], root, .009)


def _locust_exterior(m, root):
    # Enclosures are a closed appearance study; none contains an interior system.
    box("Rear equipment base pallet", (0, 1.48, 1.46), (2.02, 1.93, .15),
        m["panel"], .025, root)
    for s in (-1, 1):
        profile = [(.63, 1.52), (2.35, 1.52), (2.35, 2.16),
                   (1.11, 2.40), (.63, 2.40)]
        side_plate("Sloped tall equipment cabinet", s * .71, .62, profile,
                   m["paint"], root, .025)
        for y in (.90, 1.36, 1.83):
            box("Cabinet exterior latch", (s * 1.033, y, 1.73),
                (.035, .13, .045), m["panel"], .009, root)
        cylinder("Cabinet circular closure", (s * 1.024, 1.13, 1.62),
                 (s * 1.048, 1.13, 1.62), .033, m["dark"], parent=root)
        tube("Short external equipment loom", [(s * .95, .68, 2.14),
             (s * 1.08, .64, 1.84), (s * 1.09, .66, 1.25),
             (s * .82, .78, 1.24)], .024, m["rubber"], root)
        box("Front external equipment rail", (s * .96, .65, 1.35),
            (.18, .62, .10), m["panel"], .02, root)
    cylinder("Fixed director pedestal", (0, 1.22, 2.19), (0, 1.22, 2.59),
             .26, m["panel"], vertices=40, parent=root)
    box("Large covered LOCUST exterior housing", (0, 1.23, 2.94),
        (1.43, .94, .78), m["paint"], .025, root)
    box("Director front central dark recess", (0, .746, 2.96),
        (.55, .018, .60), m["dark"], .015, root)
    for s in (-1, 1):
        disc("Large closed upper protective face", s * .49, .730, 3.11,
             .18, m["panel"], root, .025)
        disc("Small closed lower protective face", s * .49, .729, 2.79,
             .101, m["panel"], root, .025)
        tube("Director front cover frame", [(s * .30, .712, 2.60),
             (s * .30, .712, 3.27), (s * .66, .712, 3.27)],
             .018, m["panel"], root)
        for i in range(7):
            box("Director side ventilation shadow", (s * .727, 1.26,
                2.75 + i * .056), (.012, .29, .023), m["seam"], .004, root)
        for y in (.86, 1.58):
            bolt("Director exterior side fixing", (s * .729, y, 3.23),
                 (s, 0, 0), m["panel"], root, .01)
    for z in (2.78, 3.17):
        tube("Visible front cross brace", [(-.30, .70, z), (0, .66, z + .06),
             (.30, .70, z)], .024, m["panel"], root)
    box("Closed centre front cover", (0, .704, 2.97), (.33, .035, .25),
        m["panel"], .025, root)
    # The photo shows small closed panels at the cab roof and rear deck corners.
    _covered_sensor("Cab left covered panel", (-.75, -.31, 2.68), -.52, m, root)
    _covered_sensor("Cab right covered panel", (.75, .18, 2.68), .06, m, root)
    _covered_sensor("Rear covered panel", (.75, 2.42, 1.76), -.55, m, root)
    cylinder("Photographed upright equipment rail", (.81, .64, 1.44),
             (.81, .64, 3.24), .022, m["panel"], parent=root)


def build(mats, root):
    """Four local-X wheel pivots, with all covered mounted equipment fixed."""
    _carrier(mats, root)
    _windows_and_doors(mats, root)
    _lighting_and_grille(mats, root)
    _locust_exterior(mats, root)
    pivots = {}
    for side, suffix in [(-1, "l"), (1, "r")]:
        for y, axle in [(-1.77, "f"), (1.77, "r")]:
            name = "wheel_" + axle + suffix
            pivots[name] = tactical_wheel(name, (side * 1.015, y, .571),
                                          side, .569, .201, mats, root)
    return pivots

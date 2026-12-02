"""Original exterior of a documented Wolf 110 single-cab bikini pickup.

Nose -Y, Z up, metres. Closed panels, opaque glass and an empty visible bed.
This follows an ex-MoD conversion, not the standard full-canvas Wolf body.
"""

import math

from apache_primitives import box, cylinder, tube
from boxer_parts import bolt, face_plate, section, side_plate
from landrover_parts import body_fixings, body_wheel_panel, bonnet_tools, disc, wheel


def _body(m, root):
    box("Closed chassis underside", (0, 0, .48), (1.12, 4.08, .20),
        m["dark"], .04, root)
    for x in (-.43, .43):
        box("Visible chassis rail", (x, .03, .40), (.08, 4.28, .13),
            m["dark"], .014, root)
    # Curved wing lips are joined to solid side skins, leaving open tyre wells.
    for s in (-1, 1):
        body_wheel_panel("Front pressed wing", s, -1.55, (-2.08, -.77), 1.19, m, root)
        body_wheel_panel("Rear open-bed side", s, 1.244, (.29, 2.20), 1.27, m, root)
        box("Rounded front wing top", (s * .72, -1.43, 1.18),
            (.25, 1.30, .09), m["paint"], .045, root)
        box("Door sill", (s * .785, -.23, .54),
            (.10, 1.13, .10), m["panel"], .02, root)
    bonnet = [
        [(-.62, -2.065, 1.17), (.62, -2.065, 1.17), (.66, -2.065, 1.255),
         (.57, -2.065, 1.29), (-.57, -2.065, 1.29), (-.66, -2.065, 1.255)],
        [(-.62, -.78, 1.22), (.62, -.78, 1.22), (.66, -.78, 1.30),
         (.57, -.78, 1.34), (-.57, -.78, 1.34), (-.66, -.78, 1.30)]]
    section("Slightly crowned low Wolf bonnet", bonnet, m["paint"], root, .035)
    cabin = [(-.79, .56), (.35, .56), (.35, 2.02),
             (-.47, 1.98), (-.79, 1.39)]
    section("Closed single cab exterior", [[(x, y, z) for y, z in cabin]
            for x in (-.79, .79)], m["paint"], root, .018)
    box("Open cargo-bed floor", (0, 1.24, .80), (1.24, 1.86, .06),
        m["panel"], .012, root)
    for x in (-.59, -.43, -.27, -.11, .05, .21, .37, .53):
        box("Pressed load-bed rib", (x, 1.24, .837), (.026, 1.75, .012),
            m["paint"], .005, root)
    for s in (-1, 1):
        for y in (.52, 1.96):
            box("Bed floor beside wheel-box", (s * .695, y, .80),
                (.19, .43, .06), m["panel"], .008, root)
        box("Closed inner wheel-box top", (s * .66, 1.244, .99),
            (.32, 1.00, .28), m["paint"], .025, root)
        box("Bed upper capping rail", (s * .81, 1.24, 1.276),
            (.065, 1.94, .035), m["panel"], .012, root)
        box("Inner bed side top strip", (s * .765, 1.24, 1.22),
            (.045, 1.91, .10), m["paint"], .01, root)
    box("Closed rear tailgate", (0, 2.191, 1.00), (1.55, .065, .49),
        m["paint"], .018, root)
    box("Front straight bumper", (0, -2.18, .55), (1.79, .15, .14),
        m["panel"], .018, root)
    box("Rear chassis crossmember", (0, 2.19, .58), (1.72, .15, .15),
        m["panel"], .012, root)
    for x in (-.49, .49):
        box("Front bumper chassis bracket", (x, -2.01, .52), (.10, .40, .12),
            m["dark"], .012, root)
    # Rear fittings mount to the crossmember, avoiding unsupported details.
    box("Closed towing attachment block", (0, 2.30, .55),
        (.18, .18, .12), m["dark"], .025, root)
    tube("External towing-loop silhouette", [(-.07, 2.38, .55), (-.07, 2.42, .46),
         (0, 2.44, .44), (.07, 2.42, .46), (.07, 2.38, .55)],
         .024, m["metal"], root)


def _cab_and_canvas(m, root):
    frame = [(-.75, -.775, 1.44), (.75, -.775, 1.44),
             (.73, -.491, 1.965), (-.73, -.491, 1.965)]
    face_plate("Single windscreen rubber surround", frame, (0, .018, 0),
               m["rubber"], root, .022)
    face_plate("One-piece flat windscreen", [(-.715, -.769, 1.475),
               (.715, -.769, 1.475), (.697, -.510, 1.935), (-.697, -.510, 1.935)],
               (0, .010, 0), m["glass"], root, .018)
    for s in (-1, 1):
        cylinder("Wiper base attachment", (s * .35, -.81, 1.40),
                 (s * .35, -.79, 1.48), .012, m["dark"], parent=root)
        tube("Simple windscreen wiper", [(s * .35, -.779, 1.48),
             (s * .17, -.675, 1.66), (s * .02, -.653, 1.70)],
             .010, m["dark"], root)
        face_plate("Bulkhead vent closed cover", [(s * .05, -.810, 1.32),
                   (s * .69, -.810, 1.32), (s * .69, -.798, 1.40),
                   (s * .05, -.798, 1.40)], (0, .015, 0), m["panel"], root, .012)
        side_plate("Door fine closed seam", s * .797, .030,
                   [(-.755, .59), (.275, .59), (.275, 1.335), (-.755, 1.335)],
                   m["seam"], root, .015)
        side_plate("Flat lower door skin", s * .814, .011,
                   [(-.737, .61), (.257, .61), (.257, 1.317), (-.737, 1.317)],
                   m["paint"], root, .012)
        window = [(-.72, 1.39), (.24, 1.39), (.24, 1.947),
                  (-.443, 1.947), (-.72, 1.44)]
        side_plate("Door upper frame", s * .804, .030, window, m["panel"], root, .01)
        side_plate("Sliding door window dark gasket", s * .819, .011,
                   [(-.68, 1.425), (.205, 1.425), (.205, 1.91),
                    (-.423, 1.91), (-.68, 1.46)], m["rubber"], root, .01)
        side_plate("Flat side glazing", s * .827, .008,
                   [(-.65, 1.45), (.182, 1.45), (.182, 1.888),
                    (-.405, 1.888), (-.65, 1.48)], m["glass"], root, .008)
        box("Sliding window divider", (s * .838, -.08, 1.67),
            (.015, .018, .44), m["panel"], .004, root)
        box("Recessed door-handle dark plate", (s * .824, .15, 1.14),
            (.013, .075, .13), m["dark"], .022, root)
        box("Small recessed door pull", (s * .840, .15, 1.15),
            (.021, .032, .060), m["panel"], .009, root)
        for z in (.66, 1.30):
            box("Exposed small door hinge", (s * .838, -.72, z),
                (.035, .075, .061), m["panel"], .008, root)
            for dy in (-.020, .020):
                bolt("Hinge fixing", (s * .857, -.72 + dy, z),
                     (s, 0, 0), m["metal"], root, .005)
        tube("Mirror arm", [(s * .837, -.67, 1.36),
             (s * 1.00, -.68, 1.42), (s * 1.00, -.68, 1.53)],
             .014, m["dark"], root)
        box("Plain mirror casing", (s * 1.00, -.68, 1.59),
            (.16, .07, .23), m["dark"], .025, root)
        box("Mirror flat pane", (s * 1.00, -.641, 1.59),
            (.13, .010, .20), m["glass"], .018, root)
    roof_profile = [(-.825, 2.015), (-.78, 2.04), (-.64, 2.065),
                    (.64, 2.065), (.78, 2.04), (.825, 2.015),
                    (.825, 1.99), (-.825, 1.99)]
    section("Short softly crowned canvas cab roof",
            [[(x, y, z + .008 * math.sin(i * 1.9)) for x, z in roof_profile]
             for i, y in enumerate((-.50, -.30, -.08, .15, .38))], m["panel"], root, .012)
    box("Closed canvas back of short cab", (0, .366, 1.66),
        (1.64, .050, .79), m["panel"], .025, root)
    box("Canvas rear-window dark surround", (0, .395, 1.70),
        (.65, .012, .38), m["seam"], .045, root)
    box("Opaque rear-window exterior", (0, .405, 1.70),
        (.60, .010, .33), m["glass"], .04, root)
    for s in (-1, 1):
        box("Canvas side return", (s * .824, .31, 1.65),
            (.030, .15, .78), m["panel"], .018, root)
        tube("Canvas rear stitched edge", [(s * .75, .403, 1.30),
             (s * .75, .403, 1.99), (s * .60, .403, 2.04)],
             .004, m["seam"], root)
        cylinder("Photographed diagonal roll stay", (s * .71, .38, 1.98),
                 (s * .71, 1.20, 1.28), .025, m["dark"], parent=root)
        box("Diagonal stay foot", (s * .71, 1.20, 1.277),
            (.13, .13, .04), m["panel"], .008, root)


def _front_and_side_details(m, root):
    box("Closed front grille backing", (0, -2.075, .94),
        (.81, .025, .50), m["dark"], .02, root)
    for i in range(10):
        box("Horizontal grille blade", (0, -2.096, .716 + i * .047),
            (.80, .025, .016), m["panel"], .005, root)
    for s in (-1, 1):
        box("Front wing closed lamp panel", (s * .623, -2.075, .95),
            (.42, .045, .45), m["paint"], .035, root)
        disc("Round headlight rubber bezel", (s * .60, -2.103, .97), .104,
             m["rubber"], root)
        disc("Round headlight reflector", (s * .60, -2.118, .97), .089,
             m["metal"], root)
        for z, mat in [(1.08, "metal"), (.81, "warning")]:
            disc("Small sealed marker", (s * .755, -2.105, z), .036, m[mat], root)
        guard = [(s * .425, -2.145, .77), (s * .81, -2.145, .77),
                 (s * .81, -2.145, 1.15), (s * .425, -2.145, 1.15)]
        tube("Headlight protective outer frame", guard + guard[:1], .008, m["dark"], root)
        for z in (.83, .93, 1.03, 1.13):
            tube("Horizontal lamp guard", [(s * .43, -2.145, z),
                 (s * .805, -2.145, z)], .006, m["dark"], root)
        for z in (.79, 1.13):
            cylinder("Lamp guard short attachment", (s * .79, -2.10, z),
                     (s * .79, -2.145, z), .008, m["dark"], parent=root)
        box("Front wing amber marker", (s * .842, -1.40, 1.10),
            (.015, .07, .035), m["warning"], .009, root)
        box("Side stowage-box closed seam", (s * .837, .64, .86),
            (.025, .47, .47), m["seam"], .015, root)
        box("Shallow side stowage cover", (s * .855, .64, .86),
            (.045, .43, .43), m["paint"], .035, root)
        for y in (.42, .86):
            box("Stowage latch", (s * .887, y, .92),
                (.018, .025, .065), m["panel"], .005, root)
    # One side has the tall black snorkel visible in the selected real photograph.
    tube("External raised intake", [(.843, -.97, 1.01), (.91, -1.02, 1.22),
         (.91, -.91, 1.45), (.91, -.57, 2.15)], .047, m["dark"], root)
    cylinder("Closed snorkel cap", (.91, -.57, 2.15), (.91, -.57, 2.29),
             .080, m["dark"], radius2=.045, vertices=32, parent=root)
    for z, y in [(1.51, -.881), (1.78, -.75), (2.00, -.643)]:
        cylinder("Snorkel fixing collar", (.91, y - .008, z - .015),
                 (.91, y + .008, z + .015), .053, m["rubber"], parent=root)
    tube("Upper intake bracket", [(.79, -.55, 1.91), (.91, -.69, 1.91)],
         .012, m["panel"], root)
    bonnet_tools(m, root)


def _rear_details(m, root):
    for s in (-1, 1):
        box("Tailgate vertical seam", (s * .48, 2.228, 1.00),
            (.010, .010, .47), m["seam"], .002, root)
        for x, z, radius, mat in [(s * .67, 1.17, .031, "marking_red"),
                                  (s * .70, .78, .042, "warning"),
                                  (s * .59, .78, .046, "marking_red"),
                                  (s * .59, .91, .040, "metal")]:
            disc("Rear lamp dark casing", (x, 2.231, z), radius + .008,
                 m["dark"], root, rear=True)
            disc("Rear sealed coloured lens", (x, 2.246, z), radius,
                 m[mat], root, rear=True)
        box("Tailgate hinge cover", (s * .48, 2.24, 1.08),
            (.06, .035, .11), m["panel"], .008, root)
        box("Rear mud flap", (s * .74, 1.88, .39),
            (.24, .024, .39), m["rubber"], .004, root)
    box("Fuel filler recessed surround", (.836, 1.98, 1.02),
        (.016, .11, .22), m["dark"], .04, root)
    cylinder("Closed visible filler cap", (.841, 1.98, 1.01),
             (.863, 1.98, 1.01), .037, m["panel"], vertices=24, parent=root)
    box("Spare carrier vertical bar", (0, 2.258, 1.00), (.07, .07, .67),
        m["dark"], .008, root)
    for x in (-.34, .34):
        cylinder("Spare carrier diagonal", (0, 2.285, 1.16),
                 (x, 2.25, .75), .021, m["dark"], parent=root)
    spare = wheel("fixed_spare_wheel", (0, 2.35, 1.15), 1, m, root)
    spare.rotation_euler.z = math.pi / 2
    body_fixings(m, root)


def build_landrover(mats, root):
    """Return four local-X wheel pivots; the rear spare is fixed."""
    _body(mats, root)
    _cab_and_canvas(mats, root)
    _front_and_side_details(mats, root)
    _rear_details(mats, root)
    pivots = {}
    for side, suffix in [(-1, "l"), (1, "r")]:
        for y, axle in [(-1.55, "f"), (1.244, "r")]:
            name = "wheel_" + axle + suffix
            pivots[name] = wheel(name, (side * .743, y, .406), side, mats, root)
    return pivots

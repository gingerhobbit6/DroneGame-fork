"""MAN SV 6-tonne / HX60 4x4 with an empty, fixed dropside cargo body.

Original cosmetic exterior using Army/MOD photographs and the existing original
MAN road-wheel artwork. Metres, nose -Y, up Z and tyres on ground Z=0. No cargo,
crew, weapon mounts, attachment interfaces or operational vehicle mechanisms.
"""

import math

from apache_primitives import box, cylinder, sphere, tube
from mansv_cab import build_cab
from skysabre_parts import road_wheel, side_solid


AXLES = (("f", -2.42), ("r", 2.20))


def _chassis(mats, root):
    for side in (-1, 1):
        box("HX60 long closed chassis rail", (side * .57, .06, .99), (.17, 7.30, .24),
            mats["dark"], bevel=.015, parent=root)
    for y in (-2.42, -.90, .65, 2.20, 3.56):
        box("HX60 chassis cross member", (0, y, 1.02), (1.23, .14, .18),
            mats["dark"], bevel=.012, parent=root)
    for _, y in AXLES:
        cylinder("HX60 closed axle exterior", (-1.04, y, .626), (1.04, y, .626),
                 .091, mats["dark"], vertices=20, parent=root)
        sphere("HX60 closed axle centre cover", (0, y, .626), (.22, .19, .17),
               mats["dark"], root, segments=16, rings=8)
        for side in (-1, 1):
            outer = [(y - .73, .88), (y - .62, 1.24), (y - .40, 1.35),
                     (y + .41, 1.35), (y + .65, 1.16), (y + .74, .88)]
            inner = [(yy, zz - .075) for yy, zz in reversed(outer)]
            side_solid("HX60 angular wheel arch", outer + inner, side * 1.10,
                       .35, mats["panel"], root, .012)
    for side in (-1, 1):
        box("HX60 rear mudflap", (side * 1.08, 2.99, .62), (.36, .030, .57),
            mats["rubber"], bevel=.006, parent=root)
        box("HX60 side storage outer casing", (side * .99, .35, .90), (.47, 1.66, .61),
            mats["paint"], bevel=.025, parent=root)
        for y in (-.12, .69):
            box("HX60 closed side locker door", (side * 1.233, y, .91),
                (.020, .70, .50), mats["panel"], bevel=.014, parent=root)
            box("HX60 side locker handle", (side * 1.25, y + .18, .94),
                (.022, .052, .15), mats["dark"], bevel=.009, parent=root)
        tube("HX60 fixed side protection rail", [(side * 1.18, -.64, .57),
             (side * 1.18, 1.28, .57), (side * 1.18, 1.28, .88)],
             .027, mats["metal"], root)
        box("HX60 side amber marker", (side * 1.271, 1.21, .84), (.012, .08, .06),
            mats["warning"], bevel=.007, parent=root)


def _behind_cab(mats, root):
    # The primary Army photos show this enclosure beside the upright spare.
    for x in (-.57, .57):
        box("HX60 fixed cab-back support", (x, -1.01, 1.18), (.18, .40, .21),
            mats["dark"], bevel=.012, parent=root)
    box("HX60 cab-back equipment plinth", (0, -1.01, 1.30), (2.33, .65, .16),
        mats["panel"], bevel=.015, parent=root)
    box("HX60 closed cab-back grille enclosure", (-.62, -1.01, 2.04), (1.08, .58, 1.36),
        mats["paint"], bevel=.018, parent=root)
    box("HX60 opaque cab-back grille face", (-1.169, -1.01, 2.04), (.018, .49, 1.24),
        mats["dark"], bevel=.004, parent=root)
    for index in range(8):
        box("HX60 external grille vertical strip", (-1.183, -1.223 + index * .061, 2.04),
            (.020, .022, 1.20), mats["panel"], bevel=.003, parent=root)
    box("HX60 cab-back upper closed case", (-.62, -1.01, 2.79), (1.10, .59, .17),
        mats["panel"], bevel=.015, parent=root)
    box("HX60 static spare support base", (.57, -1.01, 1.40), (1.02, .49, .14),
        mats["dark"], bevel=.018, parent=root)
    spare = road_wheel("HX60 static upright spare", 1, 0, mats, root)
    spare.location = (.60, -1.01, 2.095)
    spare.rotation_euler.z = math.pi / 2
    spare.scale.x = .80
    del spare["axis"]


def _cargo_bed(mats, root):
    # Closed cosmetic subframe bridges the visible deck-to-chassis gap.
    for x in (-.57, .57):
        box("HX60 cargo subframe rail", (x, 1.61, 1.225), (.19, 4.60, .25),
            mats["dark"], bevel=.008, parent=root)
    for y in (-.40, .65, 1.35, 3.50):
        box("HX60 cargo subframe cross member", (0, y, 1.31), (2.42, .10, .08),
            mats["dark"], bevel=.006, parent=root)
    box("HX60 empty cargo deck", (0, 1.61, 1.42), (2.50, 4.60, .16),
        mats["panel"], bevel=.015, parent=root)
    box("HX60 empty non-slip floor", (0, 1.61, 1.508), (2.37, 4.44, .018),
        mats["dark"], bevel=.006, parent=root)
    # Restrained closed floor seams, without functional tie-down or mount points.
    for y in (-.36, .37, 1.10, 1.83, 2.56, 3.29):
        box("HX60 cargo floor shallow panel seam", (0, y, 1.519), (2.31, .010, .003),
            mats["metal"], bevel=0, parent=root)
    for side in (-1, 1):
        x = side * 1.236
        box("HX60 cargo-body lower rail", (x, 1.61, 1.42), (.075, 4.60, .15),
            mats["paint"], bevel=.012, parent=root)
        for y in (.47, 2.74):
            box("HX60 fixed closed dropside panel", (x, y, 1.80), (.060, 2.17, .62),
                mats["paint"], bevel=.012, parent=root)
            for z in (1.59, 1.80, 2.01):
                box("HX60 dropside horizontal stiffener", (x + side * .039, y, z),
                    (.022, 2.16, .035), mats["panel"], bevel=.006, parent=root)
            for dy in (-.72, 0, .72):
                box("HX60 dropside external vertical rib", (x + side * .046, y + dy, 1.80),
                    (.020, .045, .51), mats["panel"], bevel=.006, parent=root)
            for dy in (-.76, .76):
                cylinder("HX60 static dropside hinge cover", (x, y + dy - .07, 1.53),
                         (x, y + dy + .07, 1.53), .028, mats["panel"], parent=root)
        for y in (-.65, 1.61, 3.88):
            box("HX60 closed cargo corner post", (side * 1.226, y, 1.80), (.098, .095, .64),
                mats["panel"], bevel=.008, parent=root)
            box("HX60 closed dropside latch", (side * 1.284, y, 1.91), (.022, .060, .19),
                mats["metal"], bevel=.006, parent=root)
    for y in (-.65, 3.87):
        box("HX60 fixed closed cargo end panel", (0, y, 1.80), (2.40, .065, .62),
            mats["paint"], bevel=.012, parent=root)
        outward = -1 if y < 0 else 1
        for z in (1.59, 1.80, 2.01):
            box("HX60 end-panel horizontal stiffener", (0, y + outward * .041, z),
                (2.36, .022, .035), mats["panel"], bevel=.006, parent=root)
        for x in (-.80, 0, .80):
            box("HX60 end-panel vertical stiffener", (x, y + outward * .050, 1.80),
                (.045, .018, .51), mats["panel"], bevel=.006, parent=root)
    for x in (-.75, .75):
        cylinder("HX60 closed tailgate hinge cover", (x - .10, 3.925, 1.53),
                 (x + .10, 3.925, 1.53), .028, mats["panel"], parent=root)
        tube("HX60 closed tailgate handle", [(x - .08, 3.91, 1.94),
             (x - .08, 3.95, 1.94), (x + .08, 3.95, 1.94),
             (x + .08, 3.91, 1.94)], .012, mats["dark"], root)


def _rear(mats, root):
    box("HX60 rear closed bumper", (0, 3.84, .93), (2.36, .18, .17),
        mats["panel"], bevel=.020, parent=root)
    box("HX60 blank rear registration plate", (0, 3.94, 1.19), (.48, .016, .12),
        mats["dark"], bevel=.006, parent=root)
    for side in (-1, 1):
        box("HX60 rear lamp housing", (side * .94, 3.87, 1.19), (.43, .13, .18),
            mats["dark"], bevel=.014, parent=root)
        for x, material in ((.82, mats["warning"]), (1.04, mats["marking_red"])):
            box("HX60 rear coloured lamp", (side * x, 3.945, 1.19), (.16, .018, .12),
                material, bevel=.010, parent=root)
        box("HX60 rear reflector backing", (side * .92, 3.94, .94), (.40, .018, .12),
            mats["warning"], bevel=.006, parent=root)
        box("HX60 rear red reflector", (side * .92, 3.953, .94), (.17, .008, .105),
            mats["marking_red"], bevel=.004, parent=root)
        for y in (3.38, 3.68):
            box("HX60 fixed rear access tread", (side * .94, y, 1.14), (.34, .19, .055),
                mats["metal"], bevel=.008, parent=root)
            box("HX60 rear tread fixed hanger", (side * .94, y, 1.24), (.045, .065, .22),
                mats["dark"], bevel=.005, parent=root)


def build_mansv(mats, root):
    """Return four local-X road wheels; the spare and cargo body remain fixed."""
    build_cab(mats, root)
    _chassis(mats, root)
    _behind_cab(mats, root)
    _cargo_bed(mats, root)
    _rear(mats, root)
    moving = {}
    for axle, y in AXLES:
        for side, suffix in ((-1, "l"), (1, "r")):
            name = f"wheel_{axle}{suffix}"
            pivot = road_wheel(name, side, y, mats, root)
            pivot.location.x = side * 1.035
            pivot.scale.x = .80
            moving[name] = pivot
    root["configuration"] = "MAN SV 6-tonne HX60 4x4, empty fixed dropside cargo body, canopy removed."
    root["dimension_note"] = "Approximate artwork; extended mirrors exceed the MOD sheet's listed 2.55 m width."
    root["exterior_only"] = True
    return moving

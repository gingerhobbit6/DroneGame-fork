"""Original static Stormer HVM game art, based on identified public photographs.

Exterior shells only. No functional launcher, missile, drive train or optics.
Metres, nose -Y, Z up. Reference limits are in output/vehicles/stormer-research.md.
"""

import math

from apache_primitives import box, tube
from stormer_parts import closed_canister, cylinder, lamp, side_prism, tracks


def hull(mats, root):
    side_prism("Stormer sloping hull", [(-2.59, .69), (-2.35, 1.03),
               (-.93, 1.79), (2.37, 1.79), (2.55, 1.60),
               (2.50, .51), (-2.16, .51)], 1.09, mats["paint"], root)
    box("Stormer belly silhouette", (0, .05, .56), (1.84, 4.4, .22),
        mats["dark"], bevel=.045, parent=root)
    for side in (-1, 1):
        box("Stormer full length fender", (side*1.16, .03, 1.05),
            (.48, 5.22, .115), mats["paint"], bevel=.015, parent=root)
        for y in (-2.50, 2.48):
            box("Stormer rubber mud flap", (side*1.16, y, .78),
                (.47, .045, .51), mats["rubber"], bevel=.005, parent=root)
        for i, y in enumerate((-.35, .43, 1.21, 1.99)):
            box("Stormer closed side stowage", (side*1.12, y, 1.43),
                (.31, .75, .61), mats["paint"], bevel=.016, parent=root)
            box("Stormer stowage panel face", (side*1.285, y, 1.43),
                (.018, .68, .50), mats["panel"], bevel=.010, parent=root)
            box("Stormer stowage latch", (side*1.300, y-.21, 1.51),
                (.021, .063, .034), mats["metal"], bevel=.004, parent=root)
        tube("Stormer front fender edge", [(side*1.35,-2.54,1.11),
             (side*1.35,-1.65,1.19), (side*1.12,-.80,1.82)], .013, mats["panel"], root)
        lamp(side, mats, root)
    # Front hatch follows the visible sloping glacis as an exterior panel.
    hatch = box("Stormer closed front deck hatch", (-.30, -1.39, 1.56),
                (.72, .80, .035), mats["panel"], bevel=.015, parent=root)
    hatch.rotation_euler.x = math.radians(28)
    for x in (-.58, -.12):
        cylinder("Stormer hatch hinge", (x-.08, -1.02, 1.78),
                 (x+.08, -1.02, 1.78), .022, mats["paint"], parent=root)
    box("Stormer rear closed door", (0, 2.557, 1.09), (1.17, .035, 1.04),
        mats["panel"], bevel=.025, parent=root)
    box("Stormer rear door latch", (.38, 2.585, 1.19), (.08, .04, .15),
        mats["metal"], bevel=.008, parent=root)
    for side in (-1, 1):
        box("Stormer rear light housing", (side*.84, 2.57, .97), (.17, .065, .23),
            mats["dark"], bevel=.01, parent=root)
        box("Stormer rear red lamp", (side*.84, 2.608, 1.0), (.11, .012, .10),
            mats["warning"], bevel=.008, parent=root)


def roof_details(mats, root):
    for x, y, radius in [(-.52, -.60, .32), (.40, .0, .27)]:
        cylinder("Stormer closed roof hatch", (x, y, 1.78), (x, y, 1.83),
                 radius, mats["panel"], vertices=40, parent=root)
        tube("Stormer hatch handle", [(x-.08,y,1.84), (x-.08,y,1.89),
             (x+.08,y,1.89), (x+.08,y,1.84)], .013, mats["metal"], root)
    box("Stormer upper deck grille backing", (.54, -.65, 1.806), (.59, .56, .022),
        mats["dark"], bevel=.012, parent=root)
    for i in range(10):
        box("Stormer grille exterior slat", (.54, -.90+i*.052, 1.825),
            (.56, .025, .022), mats["paint"], bevel=.003, parent=root)
    for side in (-1, 1):
        # A few stowed exterior items and rails; all closed and nonfunctional.
        cylinder("Stormer stowed small cylinder", (side*.94, -.66, 1.83),
                 (side*.94, -.18, 1.83), .061, mats["paint"], vertices=20, parent=root)
        for y in (-.56, -.28):
            cylinder("Stormer stowage strap", (side*.94,y-.015,1.83),
                     (side*.94,y+.015,1.83), .065, mats["dark"], vertices=20, parent=root)
        tube("Stormer rear corner rail", [(side*.95,1.54,1.82),
             (side*.95,1.54,1.97), (side*.95,2.25,1.97),
             (side*.95,2.25,1.82)], .016, mats["paint"], root)
    # Closed vision blocks on the forward roof, no transparent interior.
    for x in (-.69, -.47, -.25):
        box("Stormer driver vision block", (x, -.91, 1.84), (.18, .11, .10),
            mats["paint"], bevel=.012, parent=root)
        box("Stormer driver vision glass", (x, -.970, 1.84), (.13, .012, .055),
            mats["glass"], bevel=.005, parent=root)


def upper_equipment(mats, root):
    cylinder("Stormer static turret base", (0, .90, 1.78), (0, .90, 1.91),
             .68, mats["panel"], vertices=48, parent=root)
    side_prism("Stormer central turret pedestal", [(.28,1.91),(1.45,1.91),
               (1.39,2.40),(.43,2.52)], .39, mats["paint"], root)
    for side in (-1, 1):
        for column in range(2):
            for row in range(2):
                closed_canister(side, column, row, mats, root)
        outline = [(.02,2.36),(.28,2.70),(1.12,2.72),
                   (1.57,2.44),(1.42,2.13),(.34,2.12)]
        shield = side_prism("Stormer bank side shield", outline, .022,
                            mats["paint"], root, bevel=.012)
        shield.location.x = side*1.10
        box("Stormer canister bank crossrail", (side*.745, .71, 2.35),
            (.78, .17, .20), mats["panel"], bevel=.012, parent=root)
        box("Stormer plain closed bank support", (side*.795, .76, 2.67),
            (.51, .15, .52), mats["paint"], bevel=.012, parent=root)
    box("Stormer central closed sight housing", (0, .17, 2.75), (.43, .43, .47),
        mats["paint"], bevel=.055, parent=root)
    cylinder("Stormer opaque sight bezel", (0,-.06,2.78), (0,-.11,2.78),
             .135, mats["dark"], vertices=32, parent=root)
    cylinder("Stormer sight front glass", (0,-.112,2.78), (0,-.115,2.78),
             .108, mats["lens"], vertices=32, parent=root)
    cylinder("Stormer upper sensor stalk", (0,.74,2.36), (0,.74,3.13),
             .105, mats["panel"], vertices=28, parent=root)
    box("Stormer upper closed sensor", (0,.74,3.23), (.32,.36,.31),
        mats["paint"], bevel=.035, parent=root)
    cylinder("Stormer upper sensor face", (0,.545,3.23), (0,.54,3.23),
             .095, mats["glass"], vertices=24, parent=root)
    # Distinct box-like roof optical housing ahead of the turret.
    cylinder("Stormer forward optical stand", (-.25,-.64,1.81),(-.25,-.64,2.14),
             .13, mats["paint"], vertices=28, parent=root)
    box("Stormer forward closed optical housing", (-.25,-.64,2.30),(.61,.44,.39),
        mats["paint"], bevel=.045, parent=root)
    for x, z, radius in [(-.40,2.32,.078),(-.15,2.30,.105)]:
        cylinder("Stormer forward optic bezel", (x,-.873,z),(x,-.894,z),
                 radius, mats["dark"], vertices=24, parent=root)
        cylinder("Stormer forward optic glass", (x,-.897,z),(x,-.900,z),
                 radius*.77, mats["lens"], vertices=24, parent=root)
    cylinder("Stormer antenna base", (.78,1.80,1.80),(.78,1.80,1.96),
             .053, mats["dark"], parent=root)
    cylinder("Stormer plain aerial", (.78,1.80,1.96),(.78,1.80,3.75),
             .008, mats["dark"], vertices=10, radius2=.003, parent=root)


def build_stormer(mats, root):
    """Build static, grounded Stormer HVM exterior artwork; no animated mechanisms."""
    tracks(mats, root)
    hull(mats, root)
    roof_details(mats, root)
    upper_equipment(mats, root)
    return {}

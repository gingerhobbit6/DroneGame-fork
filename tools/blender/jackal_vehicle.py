"""Original unarmed, open-top Jackal 2 carrier exterior for game inspection.

Metres, nose -Y, Z up, ground at zero. Photograph-led external art only: no
working vehicle systems, mounted equipment, weapon fittings or slot metadata.
Research and configuration limits: output/vehicles/jackal-research.md.
"""

import math

from apache_primitives import box, tube
from jackal_parts import (cylinder, face_disc, finishes, hoop, panel, seat,
                          side_panel, wheel)


def lower_body(mats, root):
    box("Jackal closed underbody",(0,.16,.66),(1.16,4.68,.20),
        mats["dark"],bevel=.055,parent=root)
    box("Jackal open crew floor",(0,.065,.845),(1.66,1.63,.10),
        mats["paint"],bevel=.025,parent=root)
    box("Jackal narrow front footwell",(0,-1.37,.845),(1.14,1.38,.10),
        mats["paint"],bevel=.018,parent=root)
    box("Jackal rear closed body",(0,1.62,.99),(1.14,1.92,.38),
        mats["paint"],bevel=.035,parent=root)
    box("Jackal empty rear deck",(0,1.68,1.205),(1.88,1.88,.05),
        mats["panel"],bevel=.012,parent=root)
    panel("Jackal sloping front lower skin",[(-.64,-2.39,.80),(.64,-2.39,.80),
          (.29,-2.10,.43),(-.29,-2.10,.43)],(0,.035,.015),mats["paint"],root)
    for side in (-1,1):
        box("Jackal centre sill",(side*.77,.04,.91),(.20,1.78,.39),
            mats["paint"],bevel=.018,parent=root)
        box("Jackal side step",(side*.92,.05,.63),(.23,1.66,.07),
            mats["panel"],bevel=.009,parent=root)
        tube("Jackal step outer guard",[(side*.81,-.78,.66),(side*1.00,-.65,.77),
             (side*1.00,.71,.77),(side*.81,.85,.66)],.026,mats["paint"],root)
        for y in (-.48,-.21,.06,.33,.60):
            box("Jackal step grip strip",(side*.92,y,.67),(.20,.035,.009),
                mats["dark"],bevel=.002,parent=root)
        # Broad opaque side panels follow the empty angular wheel openings.
        front = [(-2.27,1.08),(-2.27,1.65),(-1.96,1.67),(-.84,1.61),
                 (-.55,1.36),(-.55,.82),(-.80,.82),(-1.04,1.18),
                 (-2.00,1.18),(-2.20,.88)]
        side_panel("Jackal angular front cab side",side,.89,front,mats["paint"],root)
        middle = [(-.53,.80),(.90,.80),(.90,1.31),(.68,1.49),
                  (.29,1.49),(.08,1.34),(-.53,1.34)]
        side_panel("Jackal open crew side panel",side,.85,middle,mats["paint"],root)
        for y in (-1.52,1.64):
            path = [(y-.72,.83),(y-.48,1.18),(y+.48,1.18),(y+.72,.84)]
            for (ya,za),(yb,zb) in zip(path,path[1:]):
                panel("Jackal angular mudguard",[(side*.58,ya,za),(side*1.015,ya,za),
                      (side*1.015,yb,zb),(side*.58,yb,zb)],(0,0,-.035),
                      mats["paint"],root)
            tube("Jackal dark mudguard edge",[(side*1.022,yy,zz) for yy,zz in path],
                 .018,mats["rubber"],root)
            box("Jackal flexible mudflap",(side*.81,y+.73,.61),(.43,.025,.65),
                mats["rubber"],bevel=.008,parent=root)
        for y in (-.62,.76):
            box("Jackal shallow sill fastening",(side*.879,y,.91),(.015,.055,.18),
                mats["panel"],bevel=.004,parent=root)


def front_and_rear(mats, root, finish):
    # Short upright nose, with no long bonnet or later Jackal 3 windscreen.
    outline = [(-2.34,1.09),(-2.34,1.54),(-2.12,1.67),(-1.96,1.67),(-1.96,1.09)]
    panel("Jackal short closed nose",[(-.85,y,z) for y,z in outline],
          (1.70,0,0),mats["paint"],root,.012)
    box("Jackal front closed access panel",(0,-2.353,1.365),(1.12,.025,.39),
        mats["panel"],bevel=.012,parent=root)
    for x in (-.49,.49):
        for z in (1.22,1.51):
            box("Jackal front shallow latch",(x,-2.374,z),(.05,.02,.028),
                mats["paint"],bevel=.003,parent=root)
    box("Jackal closed lower front recess",(0,-2.425,.94),(.46,.07,.19),
        mats["dark"],bevel=.027,parent=root)
    box("Jackal plain front fairlead cover",(0,-2.472,.95),(.34,.025,.075),
        mats["panel"],bevel=.016,parent=root)
    for side in (-1,1):
        box("Jackal low lamp housing",(side*.67,-2.405,.95),(.43,.17,.29),
            mats["paint"],bevel=.018,parent=root)
        face_disc("Jackal round headlamp rim",side*.62,-2.503,.96,.108,
                  mats["metal"],root)
        face_disc("Jackal sealed headlamp face",side*.62,-2.512,.96,.088,
                  finish["lamp"],root,.008)
        face_disc("Jackal amber front marker",side*.83,-2.505,.945,.041,
                  mats["warning"],root,.010)
        tube("Jackal front lamp protective rail",[(side*.87,-2.67,.70),
             (side*.94,-2.57,.77),(side*.94,-2.57,1.25),
             (side*.47,-2.57,1.25),(side*.47,-2.36,1.25)],.026,mats["paint"],root)
        tube("Jackal lower front guard",[(side*.87,-2.38,.70),
             (side*.87,-2.67,.70),(0,-2.67,.70)],.025,mats["paint"],root)
        cylinder("Jackal front bumper support",(side*.60,-2.28,.70),
                 (side*.60,-2.67,.70),.026,mats["paint"],vertices=20,parent=root)
        box("Jackal rear lamp housing",(side*.72,2.545,.99),(.24,.13,.25),
            mats["dark"],bevel=.018,parent=root)
        box("Jackal rear red reflector",(side*.72,2.617,1.04),(.16,.014,.085),
            finish["red"],bevel=.012,parent=root)
        box("Jackal rear amber reflector",(side*.72,2.617,.94),(.16,.014,.065),
            mats["warning"],bevel=.010,parent=root)
        cylinder("Jackal rear bumper support",(side*.60,2.42,.73),
                 (side*.60,2.67,.73),.025,mats["paint"],vertices=20,parent=root)
    cylinder("Jackal rear guard crossbar",(-.94,2.67,.73),(.94,2.67,.73),
             .025,mats["paint"],vertices=20,parent=root)
    box("Jackal rear closed lower panel",(0,2.56,.96),(1.42,.07,.43),
        mats["paint"],bevel=.014,parent=root)


def cabin(mats, root, finish):
    for x in (-.43,.43):
        seat(x,-1.27,mats,root,finish["seat"])
    seat(0,.27,mats,root,finish["seat"])
    box("Jackal closed dashboard",(0,-1.965,1.535),(1.47,.15,.23),
        mats["panel"],bevel=.022,parent=root)
    for x,z,width in [(.43,1.56,.25),(-.37,1.56,.20),(.02,1.55,.12)]:
        box("Jackal plain instrument face",(x,-1.883,z),(width,.015,.10),
            mats["dark"],bevel=.008,parent=root)
    # Fixed simplified steering-wheel silhouette, without an operating interface.
    centre = (.43,-1.77,1.69)
    points = [(centre[0]+.174*math.sin(i*math.tau/40),
               centre[1]+.086*math.cos(i*math.tau/40),
               centre[2]+.151*math.cos(i*math.tau/40)) for i in range(41)]
    tube("Jackal static steering rim",points,.018,mats["rubber"],root)
    cylinder("Jackal steering centre",(.43,-1.80,1.67),(.43,-1.75,1.71),
             .055,mats["dark"],vertices=24,parent=root)
    cylinder("Jackal closed steering support",(.43,-1.96,1.52),centre,
             .030,mats["dark"],vertices=20,parent=root)
    for i in range(3):
        angle = i*math.tau/3
        tube("Jackal steering spoke",[centre,(centre[0]+.157*math.sin(angle),
             centre[1]+.077*math.cos(angle),centre[2]+.136*math.cos(angle))],
             .012,mats["dark"],root)
    for side in (-1,1):
        tube("Jackal fixed mirror arm",[(side*.87,-1.98,1.53),
             (side*1.07,-1.94,1.61),(side*1.07,-1.91,1.72)],.013,mats["dark"],root)
        box("Jackal mirror casing",(side*1.065,-1.91,1.755),(.13,.06,.25),
            mats["dark"],bevel=.028,parent=root)
        box("Jackal mirror face",(side*1.065,-1.875,1.755),(.105,.009,.218),
            mats["metal"],bevel=.021,parent=root)
        for y in (-.79,.65):
            box("Jackal cage mounting foot",(side*.81,y,1.43),(.13,.14,.25),
                mats["paint"],bevel=.008,parent=root)
        tube("Jackal cabin grab rail",[(side*.84,-.51,1.31),
             (side*.90,-.32,1.51),(side*.90,.10,1.51),(side*.84,.25,1.36)],
             .022,mats["paint"],root)
    hoop("Jackal main rounded roll hoop",-.73,1.44,2.32,.81,mats["paint"],root)
    hoop("Jackal rear rounded roll hoop",.79,1.38,2.11,.81,mats["paint"],root)
    for side in (-1,1):
        tube("Jackal sloping forward cage rail",[(side*.80,-2.10,1.63),
             (side*.80,-1.34,2.24),(side*.80,-.73,2.31)],.045,mats["paint"],root)
        tube("Jackal rear cage rail",[(side*.68,-.73,2.32),
             (side*.68,.79,2.11)],.044,mats["paint"],root)
    cylinder("Jackal forward cage crossbar",(-.80,-1.34,2.24),(.80,-1.34,2.24),
             .045,mats["paint"],vertices=24,parent=root)


def rear_deck(mats, root):
    for side in (-1,1):
        box("Jackal rear load-bed low side",(side*.91,1.67,1.32),(.06,1.88,.22),
            mats["paint"],bevel=.008,parent=root)
        for z in (1.44,1.64):
            box("Jackal open load rail",(side*.94,1.69,z),(.055,1.85,.05),
                mats["paint"],bevel=.007,parent=root)
        for y in (.79,1.23,1.68,2.13,2.59):
            box("Jackal load rail upright",(side*.94,y,1.43),(.06,.05,.44),
                mats["paint"],bevel=.006,parent=root)
        tube("Jackal rear deck handhold",[(side*.91,2.34,1.23),
             (side*.99,2.34,1.36),(side*.99,2.49,1.36),(side*.91,2.49,1.23)],
             .015,mats["paint"],root)
    for z in (1.26,1.44,1.64):
        box("Jackal open tail rail",(0,2.59,z),(1.92,.055,.05),
            mats["paint"],bevel=.007,parent=root)
    for x in (-.62,-.21,.21,.62):
        box("Jackal tail rail upright",(x,2.59,1.43),(.05,.055,.44),
            mats["paint"],bevel=.006,parent=root)
    for x in (-.62,0,.62):
        box("Jackal rear deck shallow grip rib",(x,1.68,1.234),(.025,1.73,.009),
            mats["panel"],bevel=.002,parent=root)


def build_jackal(mats, root):
    """Build an unarmed open carrier; only the four road wheels rotate."""
    finish = finishes()
    lower_body(mats,root)
    front_and_rear(mats,root,finish)
    cabin(mats,root,finish)
    rear_deck(mats,root)
    wheels = {}
    for side,suffix in ((-1,"l"),(1,"r")):
        for y,axle in ((-1.52,"f"),(1.64,"r")):
            name = "wheel_" + axle + suffix
            wheels[name] = wheel(name,(side*.805,y,.55),side,mats,root)
    return wheels

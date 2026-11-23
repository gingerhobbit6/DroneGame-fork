"""Original six-cell NASAMS deployed-pallet exterior, based on official photos.

Metres, nose -Y, Z up. All equipment and feet are fixed. Closed shells only,
without missiles or internal mechanisms. Sources and approximate scale are
recorded in output/vehicles/nasams-research.md.
"""

from apache_primitives import box, mesh, sphere, tube
from launcher_exterior_parts import (beam, closed_grille, cylinder,
                                      sealed_cell, static_group)


def pallet(mats, root):
    for side in (-1, 1):
        box("NASAMS pallet longitudinal side", (side*1.07,0,.47), (.16,4.50,.22),
            mats["paint"], bevel=.010, parent=root)
    for y in (-2.16,-1.12,0,1.12,2.16):
        box("NASAMS pallet cross member", (0,y,.47), (2.23,.16,.22),
            mats["paint"], bevel=.010, parent=root)
    box("NASAMS closed pallet deck", (0,0,.59), (2.18,4.30,.045),
        mats["panel"], bevel=.008, parent=root)
    for side in (-1, 1):
        for y in (-1.93,1.93):
            box("NASAMS fixed side extension", (side*1.20,y,.49), (.56,.18,.19),
                mats["paint"], bevel=.010, parent=root)
            # Stationary exterior posts and broad closed feet, no working jacks.
            x = side*1.35
            box("NASAMS closed stabiliser post", (x,y,.77), (.12,.13,1.12),
                mats["paint"], bevel=.006, parent=root)
            box("NASAMS post collar", (x,y,.49), (.18,.19,.21),
                mats["panel"], bevel=.008, parent=root)
            cylinder("NASAMS lower closed foot stem", (x,y,.04), (x,y,.30),
                     .043, mats["metal"], vertices=20, parent=root)
            cylinder("NASAMS grounded foot plate", (x,y,0), (x,y,.045),
                     .145, mats["paint"], vertices=20, parent=root)
            box("NASAMS post top cap", (x,y,1.34), (.15,.16,.035),
                mats["panel"], bevel=.005, parent=root)
    box("NASAMS forward closed equipment casing", (0,-1.60,.88), (1.98,.84,.56),
        mats["paint"], bevel=.019, parent=root)
    for x in (-.67,0,.67):
        box("NASAMS forward closed service door", (x,-2.028,.88), (.60,.025,.46),
            mats["panel"], bevel=.008, parent=root)
        box("NASAMS service door plain latch", (x+.20,-2.048,.89), (.037,.022,.09),
            mats["metal"], bevel=.003, parent=root)
    closed_grille("NASAMS opaque forward grille", 0,-2.049,.82,.47,.25,mats,root)
    for side in (-1, 1):
        box("NASAMS rear closed equipment casing", (side*.68,1.60,.83), (.60,.83,.48),
            mats["paint"], bevel=.017, parent=root)
        box("NASAMS rear service panel", (side*.68,2.023,.83), (.52,.024,.38),
            mats["panel"], bevel=.009, parent=root)
        for y in (-1.90,1.90):
            tube("NASAMS exterior closed lift loop", [(side*1.13,y-.055,.56),
                 (side*1.16,y-.055,.64), (side*1.16,y+.055,.64),
                 (side*1.13,y+.055,.56)], .012, mats["metal"], root)
    # Restrained exterior cable dressing lies against the platform.
    tube("NASAMS visible closed cable sheath", [(.83,-1.82,.72),(.95,-1.12,.625),
         (.96,-.15,.625),(.77,.62,.625),(.70,1.20,.73)], .017, mats["dark"], root)


def closed_pedestal(mats, root):
    cylinder("NASAMS static lower plinth", (0,.25,.60), (0,.25,.92),
             .64, mats["paint"], vertices=48, parent=root)
    cylinder("NASAMS static plinth top", (0,.25,.91), (0,.25,1.02),
             .58, mats["panel"], vertices=48, parent=root)
    outline = [(-.25,.98),(.93,.98),(.73,1.98),(.02,2.12)]
    n = len(outline)
    vertices = [(x,y,z) for x in (-.36,.36) for y,z in outline]
    faces = [tuple(reversed(range(n))),tuple(range(n,n*2))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    mesh("NASAMS closed pedestal silhouette",vertices,faces,mats["paint"],
         bevel=.023,parent=root)
    for side in (-1, 1):
        beam("NASAMS fixed exterior side support", (side*.62,-.77,.585),
             (side*.62,-.39,1.92), .13,.17,mats["panel"],root)
        box("NASAMS closed rack bearing cover", (side*.54,.41,1.86), (.22,.45,.40),
            mats["paint"], bevel=.028, parent=root)


def fixed_six_cell_pack(mats, root):
    pack = static_group("NASAMS fixed photographed display posture", (0,0,2.25),32,root)
    for column,x in enumerate((-.61,0,.61)):
        for row,z in enumerate((-.295,.295)):
            sealed_cell(f"NASAMS closed cell {column}-{row}",x,z,
                        3.80,.575,.535,mats,pack)
    box("NASAMS plain closed pack support", (0,.70,0), (1.86,.10,1.13),
        mats["paint"], bevel=.009, parent=pack)
    for y in (-.87,.88):
        box("NASAMS fixed pack underside cross strip", (0,y,-.59), (1.88,.13,.10),
            mats["panel"], bevel=.006, parent=pack)
    for side in (-1,1):
        box("NASAMS outer flat equipment patch", (side*.910,.18,.08), (.030,.48,.25),
            mats["panel"], bevel=.007, parent=pack)
        for z in (-.22,.36):
            tube("NASAMS plain exterior handle", [(side*.896,-.20,z),
                 (side*.95,-.20,z+.045),(side*.95,.06,z+.045),
                 (side*.896,.06,z)],.007,mats["metal"],pack)


def external_mast(mats,root):
    x,y=.96,1.23
    box("NASAMS closed mast base",(x,y,.87),(.28,.34,.52),mats["paint"],
        bevel=.018,parent=root)
    cylinder("NASAMS plain exterior mast",(x,y,1.10),(x,y,4.18),.026,
             mats["paint"],vertices=20,parent=root)
    for z in (1.40,2.29,3.20):
        cylinder("NASAMS exterior mast collar",(x,y,z-.04),(x,y,z+.04),.035,
                 mats["panel"],vertices=20,parent=root)
    cylinder("NASAMS mast closed cap base",(x,y,4.15),(x,y,4.22),.082,
             mats["panel"],vertices=24,parent=root)
    sphere("NASAMS rounded closed mast cap",(x,y,4.22),(.083,.083,.095),
           mats["paint"],root,segments=24,rings=12)
    tube("NASAMS small exterior mast cable",[(x,y,3.61),(x+.06,y+.03,3.54),
         (x+.09,y+.03,3.40),(x+.03,y+.03,3.34)],.007,mats["dark"],root)


def build_nasams(mats,root):
    """Build the photographed deployed pallet form, with every component static."""
    pallet(mats,root)
    closed_pedestal(mats,root)
    fixed_six_cell_pack(mats,root)
    external_mast(mats,root)
    return {}

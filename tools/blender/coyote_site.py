"""Original Coyote Block 2 fixed-site exterior, based on RTX's actual photos.

Metres, nose -Y, Z up. This is the photographed pallet/container form, not a
trailer. Only opaque exterior shells are modelled. See the research note at
output/vehicles/coyote-research.md for photographic sources and scale limits.
"""

from apache_primitives import box, sphere, tube
from launcher_exterior_parts import (beam, closed_grille, cylinder,
                                      sealed_cell, static_group)


def pallet_and_container(mats, root):
    for side in (-1, 1):
        box("Coyote long pallet side rail", (side*1.20, 0, .22), (.16, 4.40, .20),
            mats["paint"], bevel=.010, parent=root)
        for y in (-1.78, 1.78):
            box("Coyote pallet ground contact", (side*1.18, y, .06), (.34, .52, .12),
                mats["dark"], bevel=.008, parent=root)
        for y in (-1.52, -.78, .02, .82, 1.56):
            box("Coyote opaque pallet side recess", (side*1.287, y, .22),
                (.010, .24, .090), mats["dark"], bevel=.004, parent=root)
    for y in (-2.08, -1.12, .10, 1.13, 2.08):
        box("Coyote pallet cross member", (0, y, .22), (2.42, .15, .20),
            mats["paint"], bevel=.009, parent=root)
    box("Coyote pallet deck", (0, .12, .30), (2.34, 4.08, .04),
        mats["panel"], bevel=.008, parent=root)
    box("Coyote closed site container", (0, .18, 1.10), (2.12, 3.00, 1.56),
        mats["paint"], bevel=.018, parent=root)
    for side in (-1, 1):
        for y in (-1.29, 1.65):
            box("Coyote container corner reinforcement", (side*1.06, y, 1.10),
                (.085, .075, 1.61), mats["panel"], bevel=.006, parent=root)
        for y in (-.93, -.46, .01, .48, .95, 1.40):
            box("Coyote container shallow side rib", (side*1.071, y, 1.10),
                (.030, .047, 1.45), mats["panel"], bevel=.005, parent=root)
        for z in (.37, 1.84):
            box("Coyote container side perimeter", (side*1.07, .18, z),
                (.045, 2.98, .045), mats["panel"], bevel=.004, parent=root)
        for y in (-1.02, 1.40):
            tube("Coyote closed side lifting loop", [(side*1.055,y-.045,1.63),
                 (side*1.132,y-.045,1.59), (side*1.132,y+.045,1.59),
                 (side*1.055,y+.045,1.63)], .008, mats["metal"], root)
    for end in (-1, 1):
        y = .18 + end*1.507
        box("Coyote closed end service panel", (0, y, 1.12), (1.92, .020, 1.33),
            mats["panel"], bevel=.009, parent=root)
        for x in (-.81, .81):
            for z in (.65, 1.55):
                box("Coyote simple exterior latch", (x,y+end*.019,z),
                    (.045,.025,.095), mats["metal"], bevel=.005, parent=root)
        closed_grille("Coyote closed end grille", 0, y+end*.020, .78,
                      .81, .26, mats, root, facing=end)
        box("Coyote unmarked closed end plate", (0,y+end*.022,1.43),
            (.49,.012,.21), mats["paint"], bevel=.004, parent=root)
    # The observed crate remains an opaque visual enclosure below the four cells.
    box("Coyote top closed mounting deck", (0, .20, 1.893), (1.32, 1.53, .065),
        mats["panel"], bevel=.012, parent=root)


def fixed_four_cell_pack(mats, root):
    group = static_group("Coyote fixed display pack", (0, .08, 2.52), 50, root)
    for column, x in enumerate((-.25, .25)):
        for row, z in enumerate((-.245, .245)):
            sealed_cell(f"Coyote closed cell {column}-{row}", x, z,
                        1.95, .435, .430, mats, group)
    box("Coyote plain closed pack support", (0,.55,0), (1.00,.10,.96),
        mats["paint"], bevel=.009, parent=group)
    for x in (-.53, .53):
        box("Coyote pack side casing strip", (x, .02, -.48), (.075, 2.10, .12),
            mats["paint"], bevel=.008, parent=group)
    for side in (-1, 1):
        # Closed painted support silhouettes only; no represented working joint.
        beam("Coyote fixed closed side support", (side*.50,.65,1.85),
             (side*.50,.35,2.50), .12, .16, mats["paint"], root)
    box("Coyote closed lower pack backing", (0,.49,1.98), (1.10,.80,.32),
        mats["paint"], bevel=.025, parent=root)


def external_masts(mats, root):
    x, y = -.83, .82
    box("Coyote mast closed base", (x,y,1.91), (.24,.25,.20),
        mats["panel"], bevel=.012, parent=root)
    cylinder("Coyote tall exterior mast", (x,y,1.90), (x,y,5.66), .061,
             mats["paint"], vertices=24, radius2=.039, parent=root)
    for z in (2.35, 3.52, 4.77, 5.53):
        box("Coyote mast collar", (x,y,z), (.15,.16,.105),
            mats["panel"], bevel=.008, parent=root)
    cylinder("Coyote mast upper post", (x,y,5.54), (x,y,6.29), .043,
             mats["paint"], vertices=20, parent=root)
    for z in (5.58, 6.29):
        box("Coyote mast array end plate", (x,y,z), (.53,.53,.060),
            mats["paint"], bevel=.008, parent=root)
    for side in (-1, 1):
        box("Coyote closed pale mast panel", (x+side*.225,y,5.94), (.080,.37,.66),
            mats["stencil"], bevel=.022, parent=root)
        box("Coyote closed pale mast panel", (x,y+side*.225,5.94), (.37,.080,.66),
            mats["stencil"], bevel=.022, parent=root)
    # A restrained external cable loop visible on the manufacturer photograph.
    tube("Coyote visible mast cable", [(x+.07,y,5.58), (x+.21,y+.04,5.26),
         (x+.23,y+.05,4.97), (x+.13,y+.06,4.79),
         (x+.08,y+.06,4.98), (x+.07,y+.04,5.42)], .010, mats["dark"], root)
    tube("Coyote mast cable descent", [(x+.07,y,5.43), (x+.10,y,4.72),
         (x+.09,y,3.70), (x+.09,y,2.45), (x+.16,y,1.86)], .008, mats["dark"], root)
    cylinder("Coyote short plain corner mast", (.85,1.39,1.86), (.85,1.39,2.88),
             .023, mats["paint"], vertices=16, parent=root)
    cylinder("Coyote short mast closed cap", (.85,1.39,2.88), (.85,1.39,2.91),
             .060, mats["panel"], vertices=20, parent=root)
    # Small closed rear top fitting in the launch photographs, no open outlet.
    cylinder("Coyote closed rear top fitting", (.65,.95,1.87), (.65,.95,2.71),
             .038, mats["panel"], vertices=20, parent=root)
    sphere("Coyote rear fitting cap", (.65,.95,2.71), (.042,.042,.027),
           mats["dark"], root, segments=16, rings=8)


def build_coyote(mats, root):
    """Build the static photographed fixed-site form, with no moving parts."""
    pallet_and_container(mats, root)
    fixed_four_cell_pack(mats, root)
    external_masts(mats, root)
    return {}

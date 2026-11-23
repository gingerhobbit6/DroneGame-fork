"""Original closed exterior of the photographed 2024-25 RFDEW demonstrator.

Game ID laser_rfdew, displayed as RapidDestroyer. No emitting components,
internal equipment or operational articulation are represented. Metres,
nose -Y and up +Z; only four carrier wheels have display-animation pivots.
"""

from apache_primitives import box, cylinder, tube
from skysabre_parts import side_solid
from rapid_truck import build_carrier, truck_materials


def _front_enclosure(mats, root):
    box("Tall closed olive equipment enclosure", (0, -.17, 2.58), (2.20, 1.66, 2.10),
        mats["paint"], bevel=.035, parent=root)
    for side in (-1, 1):
        x = side * 1.108
        box("Enclosure side door seal", (x, -.17, 2.57), (.018, 1.44, 1.90),
            mats["seam"], bevel=.012, parent=root)
        box("Closed side equipment door", (x + side * .014, -.17, 2.57), (.018, 1.40, 1.86),
            mats["panel"], bevel=.012, parent=root)
        for z in (1.91, 2.56, 3.20):
            box("Enclosure external door hinge", (x + side * .035, -.77, z),
                (.045, .12, .045), mats["metal"], bevel=.005, parent=root)
        box("Enclosure black latch", (x + side * .039, .36, 2.62), (.03, .035, .17),
            mats["dark"], bevel=.005, parent=root)
        box("Dark closed radiator face", (side * .68, -.17, 3.644), (.45, 1.24, .012),
            mats["dark"], bevel=.004, parent=root)
        for y in (-.65, -.48, -.31, -.14, .03, .20, .37):
            box("Radiator cover slat", (side * .68, y, 3.657), (.43, .035, .015),
                mats["panel"], bevel=.003, parent=root)
    for x, y in ((-.76, -.57), (.69, .22)):
        cylinder("Closed roof sensor foot", (x, y, 3.63), (x, y, 3.80),
                 .12, mats["dark"], vertices=20, parent=root)
        # MOD's roof caps have broad skirts and angular tapered crowns.
        for label, low, high, top_radius in (("skirt", 3.76, 3.83, .20),
                                              ("crown", 3.83, 4.10, .07)):
            cap = cylinder(f"Faceted pale roof cap {label}", (x, y, low), (x, y, high),
                           .20, mats["pale"], vertices=8, radius2=top_radius, parent=root)
            for face in cap.data.polygons:
                face.use_smooth = False
    tube("Roof accessory bracket", [(.10, -.40, 3.63), (.10, -.40, 3.95),
         (.10, -.24, 4.04)], .022, mats["metal"], root)
    box("Closed roof accessory housing", (.10, -.22, 4.06), (.20, .18, .12),
        mats["dark"], bevel=.02, parent=root)


def _pale_housing(mats, root):
    # The silhouette follows the pale faceted exterior in MOD's trial photo.
    outline = [(.55, 1.65), (.36, 2.63), (.74, 3.15), (1.27, 4.18),
               (1.62, 4.22), (2.00, 3.56), (2.63, 3.32), (2.88, 2.75), (2.73, 1.65)]
    side_solid("Closed faceted RFDEW demonstrator housing", outline, 0, 1.83,
               mats["pale"], root, .025)
    box("Dark closed housing plinth", (0, 1.60, 1.60), (1.91, 2.29, .13),
        mats["dark"], bevel=.02, parent=root)
    for side in (-1, 1):
        x = side * .928
        for y in (.84, 1.58, 2.29):
            box("Housing closed service panel seam", (x, y, 2.26), (.017, .59, 1.00),
                mats["pale_edge"], bevel=.008, parent=root)
            box("Housing closed service panel", (x + side * .012, y, 2.26),
                (.015, .56, .97), mats["pale"], bevel=.008, parent=root)
        box("Recessed dark side vent", (x + side * .025, .84, 2.34), (.014, .39, .39),
            mats["dark"], bevel=.005, parent=root)
        for z in (2.18, 2.24, 2.30, 2.36, 2.42, 2.48):
            box("Closed vent surface louvre", (x + side * .035, .84, z), (.018, .38, .025),
                mats["pale_edge"], bevel=.003, parent=root)
        for y in (.56, 1.10, 1.85, 2.56):
            for z in (1.87, 2.66):
                cylinder("Small external panel fastener", (x + side * .025, y, z),
                         (x + side * .032, y, z), .014, mats["metal"], vertices=8, parent=root)
        box("Blank yellow exterior warning label", (x + side * .029, 2.29, 2.44),
            (.018, .23, .26), mats["label"], bevel=.003, parent=root)
        tube("Fixed outside cable cover", [(side * .86, 2.62, 3.18),
             (side * .86, 2.76, 3.58), (side * .86, 2.51, 3.85)],
             .028, mats["rubber"], root)


def _upper_exterior(mats, root):
    # Opaque cosmetic panels represent only the public photograph's outer face.
    # Their regular ribs are an artistic simplification, not emitter geometry.
    box("Fixed upper equipment support", (0, 2.03, 3.78), (1.11, .64, .38),
        mats["pale_edge"], bevel=.045, parent=root)
    box("Opaque upper panel backing", (0, 2.14, 4.38), (1.64, .28, 1.16),
        mats["pale"], bevel=.035, parent=root)
    for side in (-1, 1):
        box("Upper frame side rail", (side * .87, 2.31, 4.39), (.08, .18, 1.35),
            mats["pale_edge"], bevel=.01, parent=root)
    for z in (3.90, 4.38, 4.87):
        box("Upper exterior cross rail", (0, 2.315, z), (1.84, .13, .055),
            mats["pale_edge"], bevel=.006, parent=root)
    for x in (-.64, -.43, -.22, 0, .22, .43, .64):
        box("Shallow opaque outer-face rib", (x, 2.292, 4.38), (.025, .026, .92),
            mats["pale_edge"], bevel=.004, parent=root)
    for z in (4.04, 4.17, 4.30, 4.43, 4.56, 4.69):
        box("Shallow outer face cross rib", (0, 2.308, z), (1.47, .022, .019),
            mats["pale_edge"], bevel=.003, parent=root)
    box("Closed upper accessory camera", (-.45, 1.93, 5.01), (.28, .25, .23),
        mats["pale"], bevel=.025, parent=root)
    cylinder("Opaque accessory camera face", (-.45, 2.055, 5.01), (-.45, 2.071, 5.01),
             .073, mats["lens"], vertices=24, parent=root)
    box("Upper plain safety label", (.53, 2.32, 4.68), (.22, .014, .24),
        mats["label"], bevel=.003, parent=root)


def build_rapid_destroyer(mats, root):
    """Create the fixed demonstrator exterior and return its four wheel pivots."""
    mats = truck_materials(mats)
    moving = build_carrier(mats, root)
    _front_enclosure(mats, root)
    previous = set(root.children)
    _pale_housing(mats, root)
    _upper_exterior(mats, root)
    # Keep the pale assembly clear of the olive cabinet while both remain
    # within the photographed carrier's flatbed silhouette.
    for obj in set(root.children) - previous:
        obj.location.y += .40
    root["configuration"] = "Photographed 2024-25 RFDEW demonstrator; approximate MAN-style 4x4 carrier."
    root["exterior_only"] = True
    return moving

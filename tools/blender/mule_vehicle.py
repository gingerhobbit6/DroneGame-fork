"""Representative THeMIS-class Mule cargo UGV, original nonfunctional artwork.

The game calls this vehicle Mule. Manufacturer imagery informs its appearance;
it is not represented as surveyed CAD or a particular production configuration.
Metres, Blender Z up, nose -Y, ground Z=0, all geometry static beneath root.
"""

from mathutils import Vector

from apache_primitives import box, cylinder, sphere, tube
from mule_parts import beam, bolt, flat_caps, lattice_grille, side_prism, track_belt, wheels


def _pod(x, mats, root):
    sign = -1 if x < 0 else 1
    side_prism("Closed track-pod casing", x, .45, [
        (-1.12, .44), (-1.04, .76), (-.76, .94), (.76, .94),
        (1.12, .74), (1.15, .45), (.89, .245), (-.87, .245),
    ], mats["paint"], root)
    side_prism("Sloped upper track hood", x, .50, [
        (-1.23, .76), (-.84, 1.105), (.84, 1.105), (1.23, .76),
        (1.18, .71), (.78, .94), (-.78, .94), (-1.18, .71),
    ], mats["paint"], root)
    for y_sign in (-1, 1):
        # Thin black rubber flap follows the sloping hood, clear of the tread.
        side_prism("Flexible end mud flap", x, .49, [
            (y_sign * 1.19, .785), (y_sign * 1.245, .69),
            (y_sign * 1.22, .67), (y_sign * 1.165, .765),
        ], mats["rubber"], root, bevel=.002)
    outer = x + sign * .229
    lattice_grille(outer, -.67, .68, .34, .85, mats, root, sign)
    # Closed circular end covers and fastener outlines retain the pod silhouette.
    for yy in (-.80, .80):
        flat_caps(cylinder("Closed rounded pod access cover", (outer - sign * .008, yy, .57),
                           (outer + sign * .004, yy, .57), .265,
                           mats["panel"], vertices=48, parent=root))
        for dy, dz in [(-.16, -.12), (-.16, .12), (.16, -.12), (.16, .12)]:
            bolt("Access cover bolt", (outer + sign * .003, yy + dy, .57 + dz),
                 (sign, 0, 0), mats["metal"], root)
    inner = x - sign * .231
    lattice_grille(inner, -.69, .69, .38, .86, mats, root, -sign)
    for z in (.30, .89):
        for y in (-.67, -.22, .22, .67):
            bolt("Side-panel fixing", (outer - sign * .005, y, z),
                 (sign, 0, 0), mats["metal"], root)
    for yy in (-.55, .20):
        box("Upper service hatch", (x, yy, 1.111), (.40, .61, .012),
            mats["panel"], bevel=.012, parent=root)
        for y in (yy - .26, yy + .26):
            for xx in (x - .15, x + .15):
                bolt("Hatch captive fastener", (xx, y, 1.117), (0, 0, 1),
                     mats["dark"], root, radius=.007)
        tube("Hatch recessed carry handle", [(x - .060, yy, 1.118),
                                               (x - .060, yy, 1.142),
                                               (x + .060, yy, 1.142),
                                               (x + .060, yy, 1.118)],
             .006, mats["dark"], root)
    for yy in (-.72, .73):
        sphere("Upper protective bumper", (x + sign * .16, yy, 1.113),
               (.027, .027, .020), mats["rubber"], root)
    for yy in (-.65, -.18, .28, .69):
        bolt("Upper side fastening", (x + sign * .249, yy, 1.030),
             (sign, 0, 0), mats["dark"], root, radius=.006)
    _end_lights(x, mats, root)
    _sensors(x, mats, root)


def _end_lights(x, mats, root):
    for sign in (-1, 1):
        centre = Vector((x, sign * 1.055, .918))
        normal = Vector((0, sign * .663, .749)).normalized()
        up = Vector((0, -sign * .749, .663)).normalized()
        panel = box("End light recess", centre, (.31, .018, .090),
                    mats["dark"], bevel=.012, parent=root)
        panel.rotation_euler.x = sign * .85
        # Every visible fitting follows the same sloping hood plane.
        for offset in (-.070, -.035, 0, .035, .070):
            point = centre + Vector((offset, 0, 0)) + normal * .009
            flat_caps(cylinder("Covered light lens", point, point + normal * .003, .012,
                               mats["glass"], vertices=20, parent=root))
        strip = box("Amber marker strip", centre + up * .048 + normal * .008,
                    (.24, .007, .012), mats["warning"], bevel=.003, parent=root)
        strip.rotation_euler.x = sign * .85
        for dx in (-.18, .18):
            bolt("Lamp surround fastener", centre + Vector((dx, 0, 0)) - normal * .003,
                 normal, mats["dark"], root, radius=.007)


def _sensors(x, mats, root):
    sign = -1 if x < 0 else 1
    # Stock-style exterior windows and protected caps, without internal sensors.
    box("Side observation recess", (x + sign * .251, .53, 1.027),
        (.008, .115, .070), mats["dark"], bevel=.008, parent=root)
    cylinder("Side observation glass", (x + sign * .253, .53, 1.027),
             (x + sign * .258, .53, 1.027), .021,
             mats["glass"], vertices=24, parent=root)
    box("Emergency button recess", (x + sign * .251, .27, 1.026),
        (.008, .075, .060), mats["dark"], bevel=.005, parent=root)
    cylinder("Exterior stop button", (x + sign * .255, .27, 1.026),
             (x + sign * .265, .27, 1.026), .014,
             mats["marking_red"], vertices=20, parent=root)
    cylinder("Protected upper observation mount", (x, -.72, 1.106), (x, -.72, 1.136),
             .055, mats["paint"], vertices=24, parent=root)
    cylinder("Upper dark optical band", (x, -.72, 1.136), (x, -.72, 1.155),
             .047, mats["glass"], vertices=32, parent=root)
    cylinder("Upper optical weather cap", (x, -.72, 1.155), (x, -.72, 1.160),
             .049, mats["metal"], vertices=32, parent=root)
    cylinder("Radio aerial foot", (x, .70, 1.105), (x, .70, 1.137),
             .027, mats["dark"], vertices=20, parent=root)
    cylinder("Short radio aerial exterior", (x, .70, 1.13), (x, .70, 1.50),
             .009, mats["dark"], vertices=16, radius2=.006, parent=root)


def _deck(mats, root):
    # An empty, closed load bed avoids promising a specific payload attachment.
    box("Central closed cargo deck", (0, 0, .445), (1.10, 1.92, .09),
        mats["paint"], bevel=.014, parent=root)
    box("Cargo deck dark anti-slip insert", (0, 0, .494), (1.01, 1.81, .009),
        mats["dark"], bevel=.004, parent=root)
    for i in range(21):
        box("Deck transverse anti-slip rib", (0, -.86 + i * .086, .503),
            (.98, .012, .009), mats["metal"], bevel=.002, parent=root)
    for i in range(13):
        box("Deck longitudinal anti-slip rib", (-.47 + i * .0783, 0, .502),
            (.010, 1.76, .009), mats["metal"], bevel=.002, parent=root)
    for x in (-.51, .51):
        beam("Deck edge rail", (x, -.94, .515), (x, .94, .515),
             .026, .032, mats["panel"], root)
    for y in (-.94, .94):
        beam("Deck end rail", (-.53, y, .515), (.53, y, .515),
             .030, .030, mats["panel"], root)
        for x in (-.41, .41):
            tube("Fixed tie-down ring", [(x - .035, y, .455),
                                          (x - .041, y, .382),
                                          (x, y, .356),
                                          (x + .041, y, .382),
                                          (x + .035, y, .455)],
                 .009, mats["metal"], root)
            bolt("Deck anchor fastener", (x, y, .527), (0, 0, 1),
                 mats["metal"], root, radius=.008)
    for y in (-.60, .60):
        box("Closed underside crossmember", (0, y, .394), (1.19, .10, .10),
            mats["panel"], bevel=.008, parent=root)


def build_mule(mats, root):
    mats = dict(mats)
    # The reference hatches, wheel covers and pod shell share one olive coating.
    mats["panel"] = mats["paint"]
    root["representation"] = "Representative THeMIS-class empty cargo UGV, not surveyed CAD"
    root["body_dimensions_reference_m"] = "2.50 x 2.10 x 1.16; aerials extend above body"
    root["track_animation"] = "Static exterior tracks; no drivetrain or suspension simulation"
    _deck(mats, root)
    for x in (-.80, .80):
        track_belt(x, mats, root)
        wheels(x, mats, root)
        _pod(x, mats, root)
    return {}

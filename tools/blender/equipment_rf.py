"""Original external housings based on RF detector product photographs."""

import math

from apache_primitives import box, cylinder, label, tube
from equipment_radio_parts import bolts, flange_bolts, group, lathe, local_material, stand


def build_dedrone(m, root):
    head, _ = stand(m, root)
    blue = local_material("RF-360 blue identity band", (.015, .26, .55), .48)
    lathe("RF-360 moulded lower shell", [(.025, .035), (.04, .095), (.072, .138),
          (.11, .149), (.20, .15)], m["paint"], head, split_caps=True)
    lathe("RF-360 upper shell", [(.201, .15), (.29, .15), (.37, .137),
          (.414, .124), (.427, .106), (.43, .012)], m["paint"], head, split_caps=True)
    cylinder("Blue identification band", (0, 0, .235), (0, 0, .270), .1507, blue, 64, parent=head)
    cylinder("Moulded shell seam", (0, 0, .199), (0, 0, .201), .1503, m["seam"], 64, parent=head)
    for x in (-.075, .075):
        cylinder("Underside capped connector", (x, .025, .059), (x, .025, .035), .008, m["metal"], parent=head)
    return {}


def build_wingman(m, root):
    head, _ = stand(m, root, radius=.30)
    # Wingman 103 with its attached battery, on an explicitly representative support.
    box("Wingman battery", (0, 0, .067), (.088, .050, .085), m["dark"], .008, parent=head)
    box("Wingman 103 upper casing", (0, 0, .186), (.096, .054, .154), m["paint"], .008, parent=head)
    box("Recessed face panel", (0, -.030, .181), (.076, .006, .126), m["panel"], .003, parent=head)
    for z in [.127 + i * .0105 for i in range(11)]:
        box("Moulded face rib", (0, -.035, z), (.081, .006, .0022), m["paint"], .0008, parent=head)
    for x in (-.043, .043):
        box("Protective side rail", (x, 0, .187), (.009, .065, .146), m["dark"], .003, parent=head)
    box("Battery latch", (0, -.029, .113), (.044, .006, .008), m["metal"], .002, parent=head)
    for x in (-.026, .018):
        cylinder("Top control cap", (x, .002, .258), (x, .002, .27), .007, m["dark"], parent=head)
    box("Back mounting clip", (0, .037, .18), (.047, .011, .10), m["metal"], .002, parent=head)
    bolts(head, m, .069, .105, -.038, .18, .002)
    return {}


def build_elysion(m, root):
    head, _ = stand(m, root, radius=.49)
    # Comparable ADD557SR housing, not a claimed Elysion hardware SKU.
    lathe("Comparable DF mounting neck", [(.025, .11), (.16, .13), (.21, .21)], m["metal"], head)
    lathe("Comparable DF lower shell", [(.19, .43), (.22, .52), (.27, .55)], m["paint"], head)
    cover = [(.27 + .29 * math.sin(i * math.pi / 30),
              max(.008, .53 * math.cos(i * math.pi / 30))) for i in range(16)]
    lathe("Comparable DF weather cover", cover, m["paint"], head)
    cylinder("Peripheral weather seal", (0, 0, .265), (0, 0, .272), .55, m["panel"], 64, parent=head)
    flange_bolts(head, m, .535, .273, 24)
    cylinder("Top antenna base", (0, 0, .553), (0, 0, .60), .022, m["metal"], parent=head)
    cylinder("External whip lower boot", (0, 0, .60), (0, 0, .77), .016, m["dark"], parent=head)
    cylinder("External whip", (0, 0, .77), (0, 0, 1.25), .004, m["metal"], 12, radius2=.002, parent=head)
    for x in (-.515, .515):
        box("Radome carrying tab", (x, 0, .29), (.046, .08, .032), m["dark"], .009, parent=head)
    return {}


def build_aartos(m, root):
    head, _ = stand(m, root, radius=.49)
    lathe("IsoLOG underside", [(.025, .11), (.08, .26), (.095, .47)], m["metal"], head)
    cylinder("IsoLOG flange", (0, 0, .095), (0, 0, .116), .48, m["paint"], 64, parent=head)
    dome = [(.116 + .289 * math.sin(i * math.pi / 30),
             max(.008, .453 * math.cos(i * math.pi / 30))) for i in range(16)]
    lathe("IsoLOG closed dome", dome, m["paint"], head)
    flange_bolts(head, m, .465, .118, 16)
    label("Direction-finding housing identification", "3D RF ARRAY", (0, -.46, .15), .027,
          m["stencil"], (math.pi / 2, 0, 0), parent=head)
    return {}


def build_airfence(m, root):
    head, _ = stand(m, root)
    white = local_material("Airfence covert cube radome", (.69, .73, .77), .35)
    receiver = group("Airfence receiver", head)
    receiver.rotation_euler.z = math.pi
    box("Receiver mounting arm", (0, -.055, .05), (.10, .14, .025), m["metal"], .003, parent=head)
    box("Airfence receiver enclosure", (0, .11, .225), (.24, .065, .41), m["dark"], .008, parent=receiver)
    for x in [-.105 + i * .015 for i in range(15)]:
        box("Receiver cooling fin", (x, .16, .225), (.005, .034, .375), m["metal"], .001, parent=receiver)
    for x in (-.133, .133):
        tube("Receiver carrying handle", [(x, .10, .08), (x * 1.15, .10, .10),
                                         (x * 1.15, .10, .35), (x, .10, .37)], .008, m["dark"], parent=receiver)
    cylinder("Receiver ventilation grille", (0, .181, .23), (0, .185, .23), .043, m["rubber"], 32, parent=receiver)
    for x in (-.035, -.017, 0, .017, .035):
        box("Ventilation grille bar", (x, .188, .23), (.003, .003, .075), m["metal"], .001, parent=receiver)
    cylinder("Antenna attachment", (0, 0, .025), (0, 0, .49), .018, m["metal"], parent=head)
    box("Covert cuboid antenna", (0, 0, .62), (.28, .28, .28), white, .022, parent=head)
    box("Antenna lower gasket", (0, 0, .481), (.25, .25, .012), m["rubber"], .015, parent=head)
    for x in (-.09, .09):
        cylinder("Radome lower fastener", (x, -.139, .512), (x, -.143, .512), .004, m["metal"], 8, parent=head)
    tube("Protected service cable", [(-.06, -.15, .41), (-.08, -.18, .46), (-.035, -.10, .49)], .006, m["rubber"], parent=head)
    return {}

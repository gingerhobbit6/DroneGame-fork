"""Distinct handheld and manpack jammer exterior studies, with original operators."""

import math

from apache_primitives import box, cylinder, tube
from equipment_jammer_parts import assembly, group, grip, operator, operator_pivot, profile, screw, sight


def start(root, front=-.40, rear=-.18, height=1.24, pack=False, lateral=0):
    head, _ = assembly(root, 0)
    operator(head, front, rear, height, pack, lateral)
    return head


def pistol(materials, root, mk4):
    head = start(root, -.54 if mk4 else -.47, -.25,
                 height=(1.35, 1.27) if mk4 else (1.34, 1.31))
    device = group('Jammer pistol exterior', head, (0, -.30, 1.40))
    length = .43 if mk4 else .34
    width = .11 if mk4 else .095
    outline = [(-length, -.04), (-length, .12), (-length + .018, .15),
               (-.12, .15), (-.07, .175), (.075, .15), (.09, -.015),
               (.025, -.07), (-.10, -.09), (-.19, -.045)]
    profile('Faceted sealed front housing', outline, width, materials['paint'], device, .012)
    box('Flat front antenna cover', (0, -length - .002, .06), (width * .91, .012, .16), materials['panel'], .014, device)
    box('Rear removable battery exterior', (0, .14, .09), (width * .82, .12, .105), materials['dark'], .008, device)
    grip(materials, device, .025, -.05)
    for side in [-1, 1]:
        x = side * (width / 2 + .002)
        if mk4:
            for index in range(7):
                y = -.10 + index * .023
                tube('Diagonal outer cooling rib', [(x, y - .01, -.005), (x, y + .019, .12)], .006, materials['panel'], device)
        else:
            box('Moulded side inset', (x, -.10, -.015), (.005, .15, .07), materials['rubber'], .005, device)
        for y, z in [(-.15, -.055), (.06, .12), (.055, -.045)]:
            screw('Housing fastener', x, y, z, materials['dark'], device)
        cylinder('Selector boss', (x, .015, -.015), (x + side * .006, .015, -.015), .012, materials['rubber'], 12, parent=device)
    for y in [-.09, -.065, -.04, -.015]:
        box('Top accessory rail tooth', (0, y, .17), (.037, .012, .012), materials['dark'], .002, device)
    # MkIII brochure specifies a 470 x 116 x 216 mm complete device. The compact
    # exterior is fitted to that envelope; the operator stays at human scale.
    device.scale = (1, 1, .85) if mk4 else (.116 / .111, .470 / .540, .216 / .395)
    operator_pivot(head)
    return {}


def build_jammer_mk4(materials, root):
    return pistol(materials, root, True)


def build_jammer_dgmk3(materials, root):
    return pistol(materials, root, False)


def build_jammer_dgtac(materials, root):
    head = start(root, -.66, -.41, (1.18, 1.27), lateral=.19)
    device = group('DroneGun Tactical exterior', head, (.19, -.43, 1.43))
    profile('Central finned housing', [(-.35, .12), (-.02, .12), (.04, -.05),
                                     (-.12, -.1), (-.18, -.18), (-.35, -.15)], .13, materials['paint'], device)
    # The distinctive open frame and triangular lower panel are visible in maker imagery.
    tube('Front open protective frame', [(0, -.35, .12), (0, -.75, .12), (0, -.78, .08),
                                       (0, -.78, -.34), (0, -.75, -.38),
                                       (0, -.25, -.38), (0, -.16, -.17)], .023, materials['paint'], device)
    profile('Triangular lower radome', [(-.75, -.23), (-.53, -.07), (-.35, -.07),
                                      (-.35, -.35), (-.53, -.35)], .10, materials['paint'], device, .014)
    cylinder('Upper cylindrical cover', (0, -.76, .055), (0, -.33, .055), .040, materials['dark'], 20, parent=device)
    box('Shoulder stock casing', (0, .18, .04), (.11, .34, .15), materials['paint'], .022, device)
    box('Stock heel pad', (0, .355, .04), (.115, .025, .16), materials['rubber'], .012, device)
    grip(materials, device, -.04, -.05)
    cylinder('Angled front grip exterior', (0, -.20, -.16), (0, -.28, -.36), .024, materials['rubber'], parent=device)
    for side in [-1, 1]:
        for index in range(8):
            y = -.33 + index * .035
            tube('Slanted casing rib', [(side * .07, y, .12), (side * .07, y + .05, -.04)], .006, materials['panel'], device)
    sight(materials, device, -.11, .13)
    operator_pivot(head)
    return {}


def build_jammer_skywiper(materials, root):
    head = start(root, -.54, -.36, (1.32, 1.28), lateral=.19)
    device = group('SkyWiper exterior', head, (.19, -.43, 1.43))
    box('Rifle imitation receiver', (0, -.06, -.02), (.073, .35, .10), materials['dark'], .012, device)
    grip(materials, device, .02, -.06)
    # Folded stock has an open triangle, unlike the solid DroneShield battery stock.
    tube('Skeletal shoulder stock', [(0, .1, .025), (0, .35, .025), (0, .35, -.13),
                                    (0, .30, -.15), (0, .1, -.04)], .023, materials['dark'], device)
    box('Stock butt pad', (0, .36, -.06), (.07, .035, .20), materials['rubber'], .012, device)
    box('Forward equipment rail', (0, -.34, .035), (.10, .42, .08), materials['metal'], .008, device)
    profile('Flared directional cover', [(-.49, -.11), (-.49, .16), (-.39, .15),
                                        (-.16, .075), (-.16, -.065)], .235, materials['paint'], device, .018)
    box('Forward rectangular antenna cover', (0, -.49, .09), (.105, .34, .09), materials['paint'], .018, device)
    cylinder('Lower cylindrical antenna cover', (0, -.16, -.10), (0, -.675, -.10), .041,
             materials['paint'], 20, parent=device)
    cylinder('Lower antenna closed cap', (0, -.676, -.10), (0, -.683, -.10), .040,
             materials['panel'], 20, parent=device)
    for side in [-1, 1]:
        for y in [-.19, -.48]:
            screw('Radome retaining screw', side * .12, y, .07, materials['metal'], device)
        tube('Visible connector lead', [(side * .09, -.135, .06), (side * .11, -.04, -.005),
                                        (side * .06, .03, -.05)], .008, materials['rubber'], device)
    box('Underbody battery case', (0, -.24, -.12), (.13, .20, .16), materials['dark'], .018, device)
    cylinder('Stowed foregrip', (0, -.45, -.055), (0, -.45, -.19), .024, materials['rubber'], parent=device)
    box('Sight mounting riser', (0, -.06, .06), (.05, .085, .06), materials['dark'], .003, device)
    sight(materials, device, -.06, .10)
    operator_pivot(head)
    return {}


def build_jammer_kvertus(materials, root):
    head = start(root, -.56, -.27, (1.24, 1.32), lateral=.10)
    device = group('Kvertus AD G-6+ exterior', head, (.10, -.33, 1.43))
    profile('Moulded broad casing', [(-.70, .10), (-.68, .14), (-.05, .14),
                                   (-.025, .10), (-.025, -.06), (-.28, -.06),
                                   (-.28, -.20), (-.46, -.20), (-.70, -.07)], .12, materials['paint'], device, .018)
    box('Lower removable battery', (0, -.16, -.13), (.115, .20, .14), materials['rubber'], .01, device)
    grip(materials, device, -.04, .035)
    tube('Top carrying handle', [(0, -.28, .14), (0, -.25, .21), (0, -.10, .21), (0, -.07, .14)], .014, materials['dark'], device)
    for side in [-1, 1]:
        x = side * .063
        box('Rear cooling-panel surround', (x, -.17, .04), (.009, .25, .16), materials['panel'], .012, device)
        cylinder('External fan grille backing', (x, -.12, .04), (x + side * .006, -.12, .04), .054, materials['dark'], 24, parent=device)
        for index in range(6):
            angle = index * math.tau / 6
            tube('Fan guard spoke', [(x + side * .009, -.12, .04),
                                     (x + side * .009, -.12 + .048 * math.cos(angle), .04 + .048 * math.sin(angle))],
                 .003, materials['dark'], device)
        for y in [-.60, -.55, -.50]:
            tube('Diagonal moulded rib', [(x, y, .075), (x, y - .045, -.055)], .008, materials['panel'], device)
        for y in [-.65, -.43, -.26, -.05]:
            screw('Exterior casing screw', x, y, .12, materials['metal'], device)
    operator_pivot(head)
    return {}


def build_jammer_neo(materials, root):
    head = start(root, pack=True)
    device = group('K-CEMA NEO backpack equipment', head, (0, .24, 1.23))
    box('Published-size sealed chassis', (0, 0, 0), (.335, .095, .265), materials['paint'], .009, device)
    for side in [-1, 1]:
        x = side * .08
        for a, b in [((x - .065, .053, -.105), (x + .065, .053, .105)),
                     ((x + .065, .053, -.105), (x - .065, .053, .105))]:
            cylinder('Raised chassis cross rib', a, b, .006, materials['panel'], 8, parent=device)
        box('Battery below chassis', (x, 0, -.21), (.135, .10, .15), materials['dark'], .013, device)
        tube('Shoulder retention strap', [(x, -.10, -.08), (x, -.16, .22), (x, -.31, .21), (x, -.40, .02)],
             .013, materials['rubber'], device)
    for x, top, radius in [(-.13, .88, .017), (0, .72, .025), (.13, .61, .006)]:
        cylinder('Antenna connector', (x, 0, .13), (x, 0, .17), .016, materials['metal'], 12, parent=device)
        cylinder('Closed antenna exterior', (x, 0, .17), (x, 0, top), radius, materials['dark'], 12,
                 radius2=radius * .65, parent=device)
        if x < 0:
            for z in [.19, .21, .23, .25, .27]:
                cylinder('Flexible antenna boot rib', (x, 0, z), (x, 0, z + .007), .022, materials['rubber'], 12, parent=device)
    for x in [-.15, -.05, .05, .15]:
        for z in [-.115, .115]:
            screw('Chassis fastener', x, .052, z, materials['metal'], device, axis='y', radius=.003)
    box('Blank remote control exterior', (0, .055, -.10), (.11, .012, .036), materials['dark'], .005, device)
    tube('Control lead', [(.14, .015, .12), (.22, -.03, .12), (.20, -.30, .15), (.14, -.39, -.05)],
         .005, materials['rubber'], device)
    operator_pivot(head)
    return {}

"""Portable, fixed-site and AUDS-inspired jammer exteriors; no working internals."""

import math

from apache_primitives import box, cylinder, sphere, tube
from equipment_jammer_parts import assembly, group, screw, tripod


def panel(materials, parent, width=.22, height=.58):
    box('Sealed antenna radome', (0, -.04, height / 2), (width, .12, height), materials['paint'], .025, parent)
    box('Front moulded cover', (0, -.106, height / 2), (width * .86, .008, height * .9), materials['panel'], .013, parent)
    box('Rear electronics enclosure', (0, .055, height / 2), (width * .82, .075, height * .82), materials['dark'], .016, parent)
    for z in [.06, height - .06]:
        box('Pole mounting saddle', (0, .11, z), (.16, .045, .035), materials['metal'], .004, parent)
    for x in [-width * .35, width * .35]:
        for z in [.045, height - .045]:
            screw('Cover fastener', x, -.112, z, materials['metal'], parent, axis='y', radius=.004)
    tube('External patch lead', [(0, .10, .08), (.06, .15, -.04), (0, .15, -.10)], .008, materials['rubber'], parent)


def portable(materials, root, small=False):
    height = 1.30 if small else 1.5
    head, support = assembly(root, height)
    tripod(materials, support, height, .5 if small else .65)
    cylinder('Head clamp', (0, 0, -.06), (0, 0, .10), .058, materials['metal'], parent=head)
    panel_group = group('Antenna carrier', head)
    panel(materials, panel_group, .18 if small else .25, .40 if small else .64)
    if not small:
        other = group('Second directional cover', head, (.31, .035, .08))
        panel(materials, other, .16, .43)
        box('Crossbar', (.15, .1, .12), (.42, .05, .05), materials['metal'], .005, head)
    return {}


def build_jammer(materials, root):
    return portable(materials, root)


def build_jammer_s(materials, root):
    return portable(materials, root, True)


def build_jammer_l(materials, root):
    # Four weatherproof covers echo the published DroneCannon fixed-site exterior.
    head, support = assembly(root, 1.7)
    tripod(materials, support, 1.7, .85)
    cylinder('Array hub', (0, 0, -.08), (0, 0, .72), .06, materials['metal'], parent=head)
    for index in range(4):
        azimuth = index * math.pi / 2
        mount = group('Fixed sector cover', head)
        mount.rotation_euler.z = azimuth
        arm = group('Sector offset', mount, (0, -.35, 0))
        panel(materials, arm, .18, .67)
        cylinder('Sector bracket', (0, 0, .2), (0, -.31, .2), .022, materials['metal'], parent=mount)
        cylinder('Round upper cover', (0, -.35, .82), (0, -.39, .82), .10, materials['panel'], 24, parent=mount)
    box('Central weatherproof junction box', (0, 0, .32), (.28, .28, .51), materials['paint'], .025, head)
    return {}


def build_jammer_auds(materials, root):
    # The inspected early AUDS partner photograph has three long cylindrical covers.
    head, support = assembly(root, 1.6)
    tripod(materials, support, 1.6, .80)
    cylinder('Pan bearing', (0, 0, -.06), (0, 0, .15), .13, materials['paint'], 24, parent=head)
    box('Pan tilt gearbox', (0, .04, .24), (.34, .25, .25), materials['paint'], .025, head)
    box('Antenna rack crossmember', (.10, .045, .28), (.46, .09, .08), materials['metal'], .006, head)
    box('Antenna spine', (.29, .045, .63), (.075, .07, .93), materials['metal'], .006, head)
    for z, length, radius in [(.29, .58, .047), (.63, .70, .058), (1.03, .83, .069)]:
        cylinder('Octagonal antenna back plate', (.29, .07, z), (.29, .018, z), radius * 1.9,
                 materials['paint'], 8, parent=head)
        cylinder('Closed cylindrical antenna cover', (.29, .012, z), (.29, -length, z), radius,
                 materials['paint'], 20, parent=head)
        cylinder('Antenna nose cap', (.29, -length - .008, z), (.29, -length, z), radius * .98,
                 materials['rubber'], 20, parent=head)
        cylinder('Antenna collar', (.29, -.045, z), (.29, -.065, z), radius * 1.12,
                 materials['metal'], 20, parent=head)
    box('Optical tracker support arm', (-.19, .045, .43), (.08, .10, .36), materials['paint'], .008, head)
    cylinder('Optical housing pivot', (-.28, 0, .57), (-.12, 0, .57), .065, materials['metal'], 20, parent=head)
    box('Illustrative optical tracker housing', (-.21, -.16, .61), (.29, .46, .29), materials['paint'], .017, head)
    box('Optical front bezel', (-.21, -.399, .61), (.27, .02, .27), materials['dark'], .012, head)
    for x, z, radius in [(-.26, .56, .065), (-.16, .68, .035)]:
        aperture = cylinder('Closed optical aperture', (x, -.414, z), (x, -.425, z), radius, materials['lens'], 24, parent=head)
        for face in aperture.data.polygons:
            if len(face.vertices) > 4:
                face.use_smooth = False
    tube('External loom', [(-.3, .05, .53), (-.32, .17, .36), (-.08, .19, .16)], .012, materials['rubber'], head)
    return {}

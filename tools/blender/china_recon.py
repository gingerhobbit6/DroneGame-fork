"""ASN-209, Wing Loong II and Dj Skywalker original exterior game studies.

Visual references and uncertainty: output/drones/china-recon-research.md.
No internal systems, functional payloads or borrowed meshes are represented.
Blender coordinates: metres, nose -Y, up Z.
"""

from apache_primitives import box, cylinder, sphere, tube
from china_recon_parts import panel, propeller, shell, wing


def build_asn209(mats, root):
    """Red/white ASN-209 exhibition exterior, referenced to CATIC/NWPU images."""
    pod = shell('ASN broad rounded central pod', [
        (-2.12, .035, 1.34, .05), (-2.04, .23, 1.36, .28),
        (-1.83, .40, 1.37, .44), (-1.46, .47, 1.36, .50),
        (-.92, .46, 1.34, .50), (-.37, .42, 1.30, .47),
        (.12, .30, 1.27, .36), (.47, .18, 1.29, .22),
        (.68, .14, 1.31, .16), (.78, .045, 1.31, .05)], mats['paint'], root)
    pod.data.materials.append(mats['foam'])
    for face in pod.data.polygons:
        if face.index > 5 * 40:
            face.material_index = 1
    for side in (-1, 1):
        wing('ASN high straight tapered wing', [
            (side * x, y, chord, z, thick) for x, y, chord, z, thick in
            [(0, -.73, .95, 1.55, .13), (.55, -.73, .95, 1.55, .13),
             (2.65, -.58, .72, 1.58, .09), (3.64, -.45, .55, 1.61, .06),
             (3.75, -.39, .46, 1.61, .025)]], mats['paint'], root, mats['foam'])
        cylinder('ASN white tail boom', (side * .98, -.50, 1.43),
                 (side * .98, 1.95, 1.32), .065, mats['foam'], radius2=.039, parent=root)
        panel('ASN vertical tail', [(side * .98, 1.32, 1.32),
              (side * .98, 1.72, 1.97), (side * .98, 2.08, 1.97),
              (side * .98, 2.12, 1.29)], (1, 0, 0), .036, mats['foam'], root)
        tube('ASN wing outer control gap', [(side * 1.7, .084, 1.60),
              (side * 3.55, .022, 1.636)], .002, mats['seam'], parent=root)
        tube('ASN narrow recovery skid', [(side * .29, -1.48, 1.05),
              (side * .31, -1.19, .50), (side * .31, .10, .50),
              (side * .27, .40, 1.04)], .019, mats['dark'], parent=root)
        cylinder('ASN wing boom fairing', (side * .98, -.55, 1.43),
                 (side * .98, -.15, 1.43), .10, mats['foam'], radius2=.073, parent=root)
    wing('ASN linking high tailplane', [(-1.03, 1.65, .50, 1.98, .045),
         (0, 1.65, .50, 1.98, .045), (1.03, 1.65, .50, 1.98, .045)],
         mats['paint'], root, mats['foam'])
    sphere('ASN lower optical fairing', (0, -1.32, .88), (.20, .24, .20),
           mats['foam'], parent=root)
    sphere('ASN dark optical window', (0, -1.505, .85), (.12, .055, .11),
           mats['lens'], parent=root)
    cylinder('ASN rear propeller housing', (0, .69, 1.31), (0, .78, 1.31),
             .04, mats['foam'], vertices=32, radius2=.03, parent=root)
    cylinder('ASN visible propeller shaft cap', (0, .77, 1.31), (0, .81, 1.31),
             .025, mats['metal'], vertices=20, parent=root)
    return {'propeller': propeller('propeller', (0, .81, 1.31), .44, mats['dark'], root)}


def _wingloong_gear(mats, root):
    for side in (-1, 1):
        cylinder('Main landing leg', (side * .42, .50, 2.03),
                 (side * 1.45, .92, .40), .065, mats['panel'], parent=root)
        cylinder('Main landing brace', (side * .34, 1.25, 2.00),
                 (side * 1.37, .92, .65), .035, mats['metal'], parent=root)
        cylinder('Main wheel tyre', (side * 1.45 - .10, .92, .32),
                 (side * 1.45 + .10, .92, .32), .32, mats['rubber'], vertices=32, parent=root)
        cylinder('Main wheel hub', (side * 1.45 - .104, .92, .32),
                 (side * 1.45 + .104, .92, .32), .17, mats['metal'], vertices=24, parent=root)
    cylinder('Nose landing leg', (0, -3.54, 1.60), (0, -3.68, .43),
             .058, mats['panel'], parent=root)
    cylinder('Nose landing brace', (0, -2.98, 1.60), (0, -3.64, .62),
             .033, mats['metal'], parent=root)
    for x in (-.12, .12):
        cylinder('Nose wheel fork', (x, -3.68, .53), (x, -3.72, .25),
                 .023, mats['panel'], parent=root)
    cylinder('Nose tyre', (-.095, -3.72, .25), (.095, -3.72, .25),
             .25, mats['rubber'], vertices=32, parent=root)
    cylinder('Nose hub', (-.10, -3.72, .25), (.10, -3.72, .25),
             .125, mats['metal'], vertices=24, parent=root)


def build_wingloong2(mats, root):
    """Wing Loong II exhibition airframe, with empty pylons and landing gear."""
    shell('Wing Loong II domed nose and fuselage', [
        (-5.5, .03, 2.35, .035), (-5.36, .38, 2.36, .37),
        (-5.04, .64, 2.47, .64), (-4.53, .79, 2.57, .80),
        (-3.80, .83, 2.60, .87), (-2.82, .78, 2.49, .78),
        (-1.68, .66, 2.29, .53), (-.40, .57, 2.23, .44),
        (1.30, .49, 2.21, .39), (3.00, .44, 2.21, .38),
        (4.25, .35, 2.23, .34), (4.73, .23, 2.25, .24)], mats['paint'], root,
        lower_chamfer=True)
    for side in (-1, 1):
        wing('Wing Loong II long tapered wing', [
            (side * x, y, chord, z, thick) for x, y, chord, z, thick in
            [(0, -.44, 2.18, 2.31, .25), (.8, -.44, 2.18, 2.31, .25),
             (3.0, -.28, 1.82, 2.33, .20), (7.2, .02, 1.16, 2.38, .13),
             (10.12, .27, .66, 2.45, .07)]], mats['paint'], root)
        panel('Wing Loong II raised tip', [(side * 10.12, .27, 2.45),
              (side * 10.23, .40, 3.29), (side * 10.23, .59, 3.29),
              (side * 10.12, .93, 2.45)], (1, 0, 0), .04, mats['paint'], root, .012)
        panel('Wing Loong II V tail', [(side * .34, 2.72, 2.28),
              (side * 2.43, 3.60, 4.10), (side * 2.50, 4.38, 4.10),
              (side * .42, 4.51, 2.33)], (side, 0, -1.2), .075, mats['paint'], root, .018)
        for x, y in [(1.80, .51), (3.28, .57), (4.73, .65)]:
            panel('Empty underwing pylon', [(side * x, y - .30, 2.27),
                  (side * x, y + .60, 2.27), (side * x, y + .50, 1.84),
                  (side * x, y - .05, 1.84)], (1, 0, 0), .11, mats['panel'], root, .015)
        tube('Outer wing control-surface seam', [(side * 6.0, 1.10, 2.46),
              (side * 9.8, .82, 2.48)], .003, mats['seam'], parent=root)
    _wingloong_gear(mats, root)
    cylinder('Optical fairing attachment collar', (0, -3.27, 1.64), (0, -3.27, 1.89),
             .21, mats['panel'], vertices=32, parent=root)
    sphere('Forward optical turret', (0, -3.27, 1.25), (.45, .46, .46), mats['panel'], parent=root)
    for x, z, r in [(-.18, 1.28, .13), (.11, 1.37, .15), (.15, 1.12, .16)]:
        sphere('Optical window', (x, -3.664, z), (r, .035, r), mats['glass'], parent=root)
    cylinder('Port rear exhaust shroud', (-.40, 3.25, 2.52), (-.48, 3.88, 2.55),
             .105, mats['metal'], vertices=24, parent=root)
    cylinder('Recessed dark exhaust end', (-.48, 3.879, 2.55), (-.482, 3.889, 2.55),
             .087, mats['dark'], vertices=24, parent=root)
    cylinder('Rear spinner', (0, 4.60, 2.25), (0, 5.35, 2.25),
             .23, mats['panel'], vertices=32, radius2=.025, parent=root)
    return {'propeller': propeller('propeller', (0, 4.93, 2.25), 1.02,
                                   mats['dark'], root, blades=3, phase=.38)}


def _skywalker_lift(mats, root):
    moving = {}
    for side, suffix in [(-1, 'l'), (1, 'r')]:
        cylinder('White longitudinal lift-motor boom', (side * .66, -.78, .77),
                 (side * .66, .64, .77), .026, mats['paint'], parent=root)
        box('White wing boom attachment', (side * .66, -.08, .791),
            (.070, .16, .05), mats['paint'], bevel=.008, parent=root)
        for y, end in [(-.73, 'f'), (.59, 'r')]:
            cylinder('Black lift motor exterior', (side * .66, y, .77),
                     (side * .66, y, .82), .060, mats['dark'], vertices=24, parent=root)
            cylinder('Lift motor silver band', (side * .66, y, .79),
                     (side * .66, y, .805), .061, mats['metal'], vertices=24, parent=root)
            cylinder('Lift motor visible shaft cap', (side * .66, y, .815),
                     (side * .66, y, .845), .016, mats['metal'], vertices=16, parent=root)
            name = f'rotor_{end}{suffix}'
            moving[name] = propeller(name, (side * .66, y, .845), .40,
                                      mats['dark'], root, axis='Z', phase=.3 * side)
    return moving


def build_skywalker(mats, root):
    """April 2025 Dj Skywalker hybrid VTOL photo, with closed external canister."""
    shell('Skywalker narrow white fuselage', [
        (-.98, .075, .73, .09), (-.975, .075, .73, .09),
        (-.83, .12, .73, .125),
        (-.51, .135, .73, .14), (-.12, .135, .74, .14),
        (.28, .105, .74, .105), (.66, .055, .75, .065),
        (.98, .025, .76, .035)], mats['paint'], root)
    for side in (-1, 1):
        wing('Skywalker straight white main wing', [
            (side * x, y, chord, z, thick) for x, y, chord, z, thick in
            [(0, -.25, .43, .81, .055), (.60, -.25, .43, .81, .055),
             (1.36, -.21, .35, .83, .040), (1.47, -.16, .29, .84, .025),
             (1.50, -.10, .20, .84, .012)]], mats['paint'], root)
        panel('Skywalker V tail', [(side * .02, .58, .76),
              (side * .47, .81, 1.13), (side * .48, 1.09, 1.13),
              (side * .03, 1.06, .78)], (side, 0, -1.2), .018, mats['paint'], root)
        for y in (-.55, .40):
            panel('Curved white landing leg', [(side * .09, y, .69),
                  (side * .17, y, .51), (side * .24, y, .29),
                  (side * .28, y, .07), (side * .25, y, .065),
                  (side * .21, y, .28), (side * .14, y, .50)],
                  (0, 1, 0), .028, mats['paint'], root, .002)
        tube('Skywalker outer aileron joint', [(side * .70, .093, .84),
              (side * 1.40, .065, .852)], .0012, mats['seam'], parent=root)
        box('Small dark wing fitting', (side * .88, -.12, .86), (.035, .018, .004),
            mats['dark'], bevel=.001, parent=root)
    cylinder('Closed black belly canister', (0, -.52, .43), (0, .16, .43),
             .145, mats['dark'], vertices=40, parent=root)
    for y in (-.40, .04):
        cylinder('Closed canister band', (0, y - .012, .43), (0, y + .012, .43),
                 .149, mats['rubber'], vertices=40, parent=root)
        box('External canister bracket', (0, y, .59), (.19, .038, .06),
            mats['dark'], bevel=.004, parent=root)
    cylinder('Nose engine display housing', (0, -.92, .73), (0, -1.16, .73),
             .071, mats['metal'], vertices=24, parent=root)
    cylinder('Small exposed top engine cover', (0, -1.025, .77), (0, -1.025, .92),
             .047, mats['metal'], vertices=24, parent=root)
    cylinder('Nose spinner', (0, -1.16, .73), (0, -1.30, .73),
             .074, mats['metal'], vertices=24, radius2=.005, parent=root)
    moving = _skywalker_lift(mats, root)
    moving['propeller'] = propeller('propeller', (0, -1.165, .73), .32,
                                     mats['warning'], root, phase=1.56)
    return moving

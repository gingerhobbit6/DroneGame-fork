"""2017 DAF LF day-cab visual study with a representative plain box body.

Original cosmetic exterior, approximate 18-tonne 4x2 configuration. Metres,
nose -Y, up Z. Body size and wheelbase are artistic choices, not surveyed CAD.
"""

import math

from apache_primitives import box, cylinder, label, mesh, tube
from daf_lf_parts import (
    cab_shell, flat_cylinder, front_glazing, front_panel, front_y,
    local_material, outward, road_wheel, roof_deflector, section, side_panel, side_x,
)


def _windows(mats, root):
    front_glazing('Windscreen black rubber border', .980, 1.76, 2.638, .10,
                  mats['rubber'], root, .015)
    front_glazing('Broad curved opaque windscreen', .945, 1.798, 2.603, .09,
                  mats['glass'], root, .023)
    for side in (-1, 1):
        outer = [(-4.25, 1.79), (-4.17, 2.55), (-4.08, 2.62),
                 (-2.81, 2.62), (-2.79, 2.10), (-2.95, 1.96), (-3.95, 1.77)]
        inner = [(-4.20, 1.83), (-4.13, 2.52), (-4.04, 2.58),
                 (-2.855, 2.58), (-2.84, 2.12), (-2.98, 2.005), (-3.94, 1.82)]
        side_panel('Side window black frame', side, outer, mats['rubber'], root, .015)
        side_panel('Opaque side window', side, inner, mats['glass'], root, .024)
        points = [(side_x(side, y, z, .034), y, z) for y, z in
                  [(-3.88, 1.83), (-3.83, 2.57)]]
        tube('Side window quarter-light divider', points, .010, mats['rubber'], root)
        door = [(-4.26, 1.13), (-4.25, 2.61), (-4.08, 2.67),
                (-2.73, 2.67), (-2.69, 1.20), (-3.07, 1.18),
                (-3.47, 1.10), (-4.26, 1.13)]
        tube('Fine cab door shut line', [(side_x(side, y, z, .009), y, z)
             for y, z in door], .0035, mats['seam'], root)
        box('Vertical black door handle', (side * 1.073, -2.92, 1.37),
            (.036, .088, .168), mats['dark'], bevel=.025, parent=root)
        for z, height in ((2.17, .43), (2.56, .25)):
            box('Black twin mirror housing', (side * 1.445, -4.23, z),
                (.18, .12, height), mats['dark'], bevel=.035, parent=root)
            box('Mirror reflecting inset', (side * 1.445, -4.164, z),
                (.15, .008, height - .045), mats['glass'], bevel=.025, parent=root)
        tube('Mirror upper support', [(side * 1.03, -4.10, 2.60),
             (side * 1.40, -4.20, 2.65), (side * 1.445, -4.23, 2.61)],
             .018, mats['dark'], root)
        tube('Mirror lower support', [(side * 1.05, -4.19, 1.82),
             (side * 1.445, -4.23, 1.91), (side * 1.445, -4.23, 2.56)],
             .015, mats['dark'], root)
        a, b = side * .13, side * .86
        tube('Resting wiper blade', [(a, front_y(a, 1.85, .044), 1.85),
             (b, front_y(b, 1.87, .044), 1.87)], .009, mats['rubber'], root)
        tube('Resting wiper arm', [(side * .47, front_y(side * .47, 1.775, .045), 1.775),
             (side * .68, front_y(side * .68, 1.86, .048), 1.86)], .006, mats['dark'], root)
    front_glazing('Slim dark windscreen sun visor', 1.012, 2.59, 2.73, .045,
                  mats['charcoal'], root, .043)


def _front(mats, root):
    outline = [(-.82, 1.53), (.82, 1.53), (.77, 1.15), (.65, .66),
               (.52, .57), (-.52, .57), (-.65, .66), (-.77, 1.15)]
    front_panel('Broad rounded LF grille surround', outline, mats['charcoal'], root, .025)
    front_panel('Silver upper grille badge panel', [(-.73, 1.48), (.73, 1.48),
                (.69, 1.28), (-.69, 1.28)], mats['silver'], root, .039)
    label('Simple original DAF name lettering', 'DAF', (0, -4.518, 1.315), .15,
          mats['charcoal'], (math.pi / 2, 0, 0), root)
    for z, width, height in ((1.135, .60, .145), (.90, .55, .16), (.685, .46, .135)):
        mouth = [(-width, z + height / 2), (width, z + height / 2),
                 (width * .97, z), (width * .82, z - height / 2),
                 (-width * .82, z - height / 2), (-width * .97, z)]
        front_panel('Closed dark LF grille opening', mouth, mats['dark'], root, .041)
        rim = [(-width, z + height * .45), (-width * .95, z - height * .12),
               (-width * .81, z - height * .52), (width * .81, z - height * .52),
               (width * .95, z - height * .12), (width, z + height * .45)]
        tube('Silver U-shaped grille trim', [(x, front_y(x, zz, .052), zz)
             for x, zz in rim], .024, mats['silver'], root)
        for i in range(15):
            x = width * .78 * (-1 + 2 * i / 14)
            box('Fine grille upright', (x, front_y(x, z, .048), z),
                (.006, .006, height * .70), mats['charcoal'], bevel=0, parent=root)
        for zz in (z - height * .15, z + height * .16):
            box('Fine grille horizontal', (0, front_y(0, zz, .05), zz),
                (width * 1.65, .006, .006), mats['charcoal'], bevel=0, parent=root)
    box('Painted low front bumper', (0, -4.45, .445), (2.16, .20, .19),
        mats['paint'], bevel=.055, parent=root)
    box('Plain front number plate', (0, -4.557, .431), (.48, .012, .106),
        mats['plate'], bevel=.004, parent=root)
    for side in (-1, 1):
        front_panel('Narrow vertical cab-corner air slot',
                    [(side * .905, 1.20), (side * 1.025, 1.21),
                     (side * 1.025, 1.59), (side * .91, 1.61)],
                    mats['charcoal'], root, .016)
        for z in (1.30, 1.43, 1.55):
            x = side * .965
            box('Cab-corner air-slot crossbar', (x, front_y(x, z, .026), z),
                (.10, .024, .016), mats['paint'], bevel=.003, parent=root)
        light = [(side * .72, .735), (side * 1.045, .735),
                 (side * 1.045, .987), (side * .76, .987)]
        front_panel('Headlamp dark surround', light, mats['rubber'], root, .030)
        glass = [(side * .745, .760), (side * 1.025, .760),
                 (side * 1.025, .963), (side * .78, .963)]
        front_panel('Clear headlamp reflector cover', glass, mats['lamp'], root, .041)
        for x, radius in ((.82, .067), (.955, .050)):
            x *= side
            y = front_y(x, .855, .047)
            flat_cylinder('Round lamp reflector', (x, y + .006, .855), (x, y, .855),
                          radius, mats['silver'], root, vertices=32)
            flat_cylinder('Headlamp optical centre', (x, y - .001, .855),
                          (x, y - .004, .855), radius * .66, mats['lamp'], root)
        front_panel('Headlamp amber upper corner', [(side * .96, .92), (side * 1.02, .92),
                    (side * 1.02, .955), (side * .96, .955)], mats['amber'], root, .049)
        box('Low fog-lamp dark inset', (side * .875, -4.558, .448), (.27, .018, .105),
            mats['charcoal'], bevel=.025, parent=root)
        box('Low clear fog lamp', (side * .875, -4.571, .448), (.225, .009, .075),
            mats['lamp'], bevel=.022, parent=root)


def _running_gear(mats, root):
    box('Closed dark chassis exterior', (0, .02, .815), (1.39, 8.56, .28),
        mats['dark'], bevel=.025, parent=root)
    for y in (-3.10, 2.20):
        cylinder('Closed axle silhouette', (-1.12, y, .50), (1.12, y, .50),
                 .092, mats['dark'], parent=root, vertices=20)
    for side in (-1, 1):
        arc = [math.radians(20 + 154 * i / 32) for i in range(33)]
        tube('Painted front wheel-arch lip', [(side * 1.072, -3.1 + .582 * math.cos(a),
             .50 + .582 * math.sin(a)) for a in arc], .023, mats['paint'], root)
        lining = [(-3.1 + .57 * math.cos(math.pi * i / 32),
                   .50 + .57 * math.sin(math.pi * i / 32)) for i in range(33)]
        section('Closed upper wheel-well lining',
                [[(side * x, y, z) for y, z in lining] for x in (.79, .80)],
                mats['dark'], root)
        for z in (.44, .70):
            box('Cab access step', (side * 1.052, -3.96, z), (.20, .50, .065),
                mats['charcoal'], bevel=.012, parent=root)
            for i in range(6):
                box('Step grip strip', (side * 1.052, -4.15 + i * .076, z + .037),
                    (.16, .016, .009), mats['silver'], bevel=.002, parent=root)
        for z in (.48, .72):
            box('Straight side protection rail', (side * 1.23, -.40, z), (.065, 3.54, .070),
                mats['silver'], bevel=.008, parent=root)
        for y in (-2.05, -.36, 1.18):
            box('Side protection bracket', (side * 1.20, y, .77), (.06, .065, .64),
                mats['silver'], bevel=.007, parent=root)
        # A closed arched rear mudguard outside the paired tyre silhouettes.
        vertices, n = [], 33
        for x in (side * .655, side * 1.274):
            for r in (.535, .555):
                for i in range(n):
                    a = math.radians(-95 + 190 * i / (n - 1))
                    vertices.append((x, 2.20 + r * math.sin(a), .50 + r * math.cos(a)))
        faces = []
        for i in range(n - 1):
            faces += [(i, i + 1, n + i + 1, n + i),
                      (2*n+i, 3*n+i, 3*n+i+1, 2*n+i+1),
                      (i, 2*n+i, 2*n+i+1, i+1), (n+i, n+i+1, 3*n+i+1, 3*n+i)]
        faces += [(0, n, 3*n, 2*n), (n-1, 3*n-1, 4*n-1, 2*n-1)]
        mesh('Rear twin-tyre mudguard', vertices, outward(vertices, faces),
             mats['rubber'], smooth=True, parent=root)
        box('Rear mudguard upper support', (side * .965, 2.20, 1.065), (.54, .08, .04),
            mats['dark'], bevel=.005, parent=root)
        box('Rear wheel mudflap', (side * .98, 2.755, .365), (.59, .025, .47),
            mats['rubber'], bevel=.005, parent=root)
    box('Closed silver side tank', (.81, -1.16, .735), (.64, 1.33, .47),
        mats['silver'], bevel=.075, parent=root)
    for y in (-1.61, -.70):
        box('Tank exterior retaining band', (.81, y, .735), (.655, .048, .484),
            mats['charcoal'], bevel=.065, parent=root)
    box('Closed opposite service cover', (-.82, -.87, .75), (.64, 1.34, .48),
        mats['charcoal'], bevel=.025, parent=root)


def _box_body(mats, root):
    box('Representative plain white box body', (0, 1.045, 2.285), (2.55, 6.85, 2.43),
        mats['paint'], bevel=.018, parent=root)
    box('Closed rear lighting fascia', (0, 4.425, .97), (2.35, .15, .28),
        mats['dark'], bevel=.010, parent=root)
    for side in (-1, 1):
        for z in (1.085, 3.485):
            box('Box-body horizontal aluminium edge', (side * 1.278, 1.045, z),
                (.028, 6.85, .034), mats['silver'], bevel=.003, parent=root)
        for y in (-2.378, 4.472):
            box('Box-body vertical aluminium corner', (side * 1.271, y, 2.285),
                (.040, .040, 2.43), mats['silver'], bevel=.006, parent=root)
        for y in (-2.16, -.35, 1.45, 3.94):
            box('Side marker black backing', (side * 1.293, y, 1.09), (.018, .10, .058),
                mats['dark'], bevel=.006, parent=root)
            box('Small amber side marker', (side * 1.306, y, 1.09), (.010, .079, .037),
                mats['amber'], bevel=.005, parent=root)
        x = side * .626
        box('Closed plain rear cargo door', (x, 4.491, 2.286), (1.224, .024, 2.31),
            mats['panel'], bevel=.006, parent=root)
        bar_x = side * .51
        cylinder('Rear door closed locking bar', (bar_x, 4.518, 1.24),
                 (bar_x, 4.518, 3.34), .012, mats['silver'], parent=root, vertices=16)
        for z in (1.28, 2.23, 3.29):
            box('Door locking-bar collar', (bar_x, 4.510, z), (.06, .045, .07),
                mats['silver'], bevel=.004, parent=root)
            box('Rear door hinge plate', (side * 1.16, 4.508, z), (.17, .018, .065),
                mats['silver'], bevel=.004, parent=root)
            cylinder('Rear door hinge barrel', (side * 1.22, 4.528, z - .052),
                     (side * 1.22, 4.528, z + .052), .013, mats['silver'], parent=root)
        box('Door bar handle', (bar_x + side * .11, 4.538, 1.87), (.25, .024, .035),
            mats['silver'], bevel=.006, parent=root)
        box('Rear lamp surround', (side * .95, 4.493, .87), (.32, .06, .17),
            mats['dark'], bevel=.018, parent=root)
        box('Rear red lamp', (side * 1.015, 4.531, .87), (.16, .015, .125),
            mats['marking_red'], bevel=.010, parent=root)
        box('Rear amber lamp', (side * .87, 4.531, .87), (.10, .015, .125),
            mats['amber'], bevel=.010, parent=root)
        box('Rear underrun support', (side * .67, 4.37, .78), (.10, .11, .49),
            mats['dark'], bevel=.006, parent=root)
    box('Rear door centre seal', (0, 4.510, 2.286), (.018, .018, 2.32),
        mats['rubber'], bevel=.002, parent=root)
    box('Rear underrun guard', (0, 4.477, .532), (2.28, .12, .14),
        mats['silver'], bevel=.015, parent=root)
    box('Plain rear registration plate', (0, 4.505, .87), (.48, .012, .11),
        mats['warning'], bevel=.004, parent=root)


def build_daf_lf(mats, root):
    """Four display wheel pivots, local X; rear dual tyres share each pivot."""
    mats = dict(mats)
    mats['silver'] = local_material('LF silver trim', (.46, .48, .49), .36, .65)
    mats['charcoal'] = local_material('LF charcoal grille and trim', (.055, .062, .067), .60)
    mats['lamp'] = local_material('LF pale headlamp reflector', (.60, .65, .65), .17, .34)
    mats['amber'] = local_material('LF amber marker', (.72, .27, .025), .29)
    mats['plate'] = local_material('LF plain front plate', (.68, .69, .65), .56)
    cab_shell(mats, root)
    roof_deflector(mats, root)
    _windows(mats, root)
    _front(mats, root)
    _running_gear(mats, root)
    _box_body(mats, root)
    moving = {}
    for side, suffix in ((-1, 'l'), (1, 'r')):
        for axle, y, x, dual in (('f', -3.10, .96, False), ('r', 2.20, 1.12, True)):
            name = 'wheel_' + axle + suffix
            moving[name] = road_wheel(name, (side * x, y, .50), side, dual, mats, root)
    root['configuration_note'] = '2017 LF day cab; representative white box body and 5.3 m wheelbase.'
    return moving

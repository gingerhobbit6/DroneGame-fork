"""Original Molniya-2 exterior study of the covered, twin-tractor configuration.

Reference: Mil.ru, 4 February 2025, Wikimedia Commons File:Molniya-2.png.
The damaged museum example photographed by Zenwort on 2 July 2026 confirms
the straight wing and conventional tail. Proportions are artistic estimates,
not surveyed dimensions. Metres, nose -Y, Z up; two propellers turn about Y.
"""

import math

import bpy

from apache_primitives import box, cylinder, mesh, sphere, tube


def _cover(mats, root):
    """Rounded upper cover over a narrow, visually closed lower fairing."""
    sections = [(-.735, .012, .667, .025), (-.715, .051, .675, .050),
                (-.65, .094, .688, .077), (-.48, .115, .696, .096),
                (-.26, .115, .692, .101), (-.04, .103, .68, .090),
                (.20, .088, .662, .069), (.43, .075, .65, .053),
                (.64, .058, .646, .037), (.74, .025, .641, .022)]
    count = 32
    vertices = []
    for y, width, z, height in sections:
        for i in range(count):
            a = math.tau * i / count
            # The lower portion is shallow and flatter than a tubular fuselage.
            zz = z + height * math.sin(a) * (1 if math.sin(a) > 0 else .5)
            vertices.append((width * math.cos(a), y, zz))
    faces = [tuple(reversed(range(count)))]
    for row in range(len(sections) - 1):
        faces.extend((row * count + i, row * count + (i + 1) % count,
                      (row + 1) * count + (i + 1) % count,
                      (row + 1) * count + i) for i in range(count))
    faces.append(tuple((len(sections) - 1) * count + i for i in range(count)))
    obj = mesh('Molniya grey upper fairing', vertices, faces, mats['paint'],
               smooth=True, parent=root)
    smooth = obj.modifiers.new('Soft formed cover', 'SUBSURF')
    smooth.levels = 1
    # Exposed side strips are opaque decorative surfaces, not internal systems.
    for side in (-1, 1):
        for y, x, z in [(-.59, .098, .689), (-.22, .111, .687), (.36, .078, .656)]:
            sphere('Small cover fastener', (side * x, y, z), (.002, .0028, .0028),
                   mats['metal'], parent=root, segments=12, rings=6)
    # A small, dark forward window is a visual approximation of the obscured camera.
    box('Forward camera window surround', (0, -.726, .659), (.036, .007, .022),
        mats['dark'], bevel=.004, parent=root)
    sphere('Forward camera glass', (0, -.731, .66), (.009, .003, .007),
           mats['lens'], parent=root, segments=16, rings=8)


def _wing(name, stations, material, root):
    vertices, steps = [], 14
    for x, y, chord, z, thickness in stations:
        for half, samples in ((1, range(steps + 1)), (-1, range(steps - 1, 0, -1))):
            for i in samples:
                t = (1 - math.cos(math.pi * i / steps)) / 2
                height = math.sin(math.pi * t) ** .65 * thickness
                vertices.append((x, y + t * chord, z + height * (.7 if half > 0 else -.3)))
    count = 2 * steps
    faces = [tuple(reversed(range(count)))]
    for row in range(len(stations) - 1):
        faces.extend((row * count + i, row * count + (i + 1) % count,
                      (row + 1) * count + (i + 1) % count,
                      (row + 1) * count + i) for i in range(count))
    faces.append(tuple((len(stations) - 1) * count + i for i in range(count)))
    return mesh(name, vertices, faces, material, smooth=True, parent=root)


def _surfaces(mats, root):
    for side in (-1, 1):
        _wing('Straight wrapped foam wing', [
            (side * x, y, chord, z, thickness) for x, y, chord, z, thickness in
            [(0, -.275, .375, .713, .042), (.12, -.275, .375, .713, .042),
             (.68, -.275, .375, .713, .042), (.77, -.265, .365, .713, .038),
             (.80, -.242, .338, .713, .022)]], mats['foam'], root)
        _wing('Rectangular tailplane', [
            (side * x, y, chord, .642, thickness) for x, y, chord, thickness in
            [(0, .475, .275, .021), (.29, .475, .275, .021),
             (.35, .483, .267, .016), (.36, .50, .245, .008)]], mats['panel'], root)
        # Shallow seams follow the curved skin, without floating cord-like ridges.
        for x in (.17, .64):
            points = []
            for sample in range(25):
                t = .025 + .95 * sample / 24
                height = .713 + .042 * .7 * math.sin(math.pi * t) ** .65
                points.append((side * x, -.275 + .375 * t, height + .0003))
            tube('Foam wing wrapping seam', points, .00055, mats['panel'], parent=root)
        tube('Aileron hinge line', [(side * .23, .019, .735), (side * .765, .019, .735)],
             .0007, mats['seam'], parent=root)
        for x in (.23, .765):
            tube('Aileron end separation', [(side * x, .019, .735),
                 (side * x, .099, .715)], .001, mats['seam'], parent=root)
        box('Covered control fairing', (side * .48, -.047, .748), (.071, .057, .013),
            mats['panel'], bevel=.004, parent=root)
        box('Control surface tab', (side * .48, .068, .727), (.014, .018, .009),
            mats['panel'], bevel=.002, parent=root)
        cylinder('Visible cosmetic control rod', (side * .48, -.018, .752),
                 (side * .48, .067, .731), .0011, mats['metal'], vertices=8, parent=root)
        tube('Elevator taped hinge', [(side * .034, .686, .65),
                                     (side * .342, .686, .65)],
             .0010, mats['seam'], parent=root)
    outline = [(.397, .65), (.527, .91), (.605, .99),
               (.727, .99), (.735, .643)]
    vertices = [(x, y, z) for x in (-.008, .008) for y, z in outline]
    n = len(outline)
    faces = [tuple(reversed(range(n))), tuple(range(n, n * 2))]
    faces.extend((i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n))
    mesh('Simple swept vertical fin', vertices, faces, mats['panel'], bevel=.003, parent=root)
    for side in (-1, 1):
        tube('Rudder hinge', [(side * .009, .682, .981), (side * .009, .685, .657)],
             .001, mats['seam'], parent=root)


def _propeller(side, mats, root):
    x = side * .35
    # Two compact external nacelles sit at the wing leading edge in the MoD still.
    box('Motor mount cover', (x, -.293, .704), (.056, .093, .044),
        mats['panel'], bevel=.004, parent=root)
    cylinder('Black motor exterior', (x, -.31, .72), (x, -.363, .72),
             .027, mats['dark'], vertices=24, parent=root)
    cylinder('Motor front cap', (x, -.363, .72), (x, -.373, .72),
             .023, mats['metal'], vertices=24, parent=root)
    key = 'propeller_left' if side < 0 else 'propeller_right'
    pivot = bpy.data.objects.new(key, None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent = root
    pivot.location = (x, -.382, .72)
    pivot.rotation_euler.y = .32 if side < 0 else -.28
    cylinder('Two blade hub', (0, -.008, 0), (0, .008, 0), .013,
             mats['dark'], vertices=20, parent=pivot)
    for sign in (-1, 1):
        # Thin, swept display blades. No aerodynamic or mechanical specification.
        outline = [(0, .012), (.008, .045), (.017, .102), (.012, .141),
                   (.002, .151), (-.007, .144), (-.012, .098), (-.011, .04)]
        verts = [(sign * xx, yy, sign * zz) for yy in (-.0014, .0014)
                 for xx, zz in outline]
        n = len(outline)
        faces = [tuple(reversed(range(n))), tuple(range(n, n * 2))]
        faces.extend((i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n))
        mesh('Slim black tractor propeller blade', verts, faces, mats['dark'],
             bevel=.0011, smooth=True, parent=pivot)
    return key, pivot


def build_molniya(mats, root):
    """Create the photographed covered Molniya-2, excluding payload internals."""
    _cover(mats, root)
    _surfaces(mats, root)
    # Two narrow opaque longitudinal rails remain visible below the cover.
    for side in (-1, 1):
        box('Lower visible rail', (side * .074, .01, .628), (.018, 1.16, .017),
            mats['metal'], bevel=.0015, parent=root)
        for y in (-.34, .16):
            box('Opaque rail attachment fairing', (side * .074, y, .644),
                (.028, .055, .032), mats['panel'], bevel=.002, parent=root)
    return dict(_propeller(side, mats, root) for side in (-1, 1))

"""Original Lancet-3 exterior study of the equal-wing 2019 configuration.

The ZALA June 2019 photo gallery supplies visible form, not engineering data.
Scale is approximately 1.65 m long with 1 m between opposite X-wing tips.
This is an inert game mesh. Nose is -Y, up is +Z, propeller axis is local Y.
Research and geometric uncertainties: output/drones/lancet-research.md.
"""

import math

import bpy

from apache_primitives import box, cylinder, mesh, sphere, tube


CENTRE_Z = 0.7
BODY = [(-0.669, 0.07, 0.069), (-0.6, 0.075, 0.072),
        (-0.35, 0.074, 0.072), (0.07, 0.07, 0.069),
        (0.45, 0.066, 0.066), (0.61, 0.062, 0.063),
        (0.685, 0.046, 0.047)]
OCTAGON = [(1, 0.6), (0.6, 1), (-0.6, 1), (-1, 0.6),
           (-1, -0.6), (-0.6, -1), (0.6, -1), (1, -0.6)]


def _body_size(y):
    for a, b in zip(BODY, BODY[1:]):
        if y <= b[0]:
            t = max(0, (y - a[0]) / (b[0] - a[0]))
            return tuple(a[i] + (b[i] - a[i]) * t for i in (1, 2))
    return BODY[-1][1:]


def _skin_loop(y, lift=0):
    width, height = _body_size(y)
    return [(x * (width + lift), y, CENTRE_Z + z * (height + lift))
            for x, z in OCTAGON]


def _loft(name, loops, material, root, smooth=False, bevel=0):
    count = len(loops[0])
    verts = [point for loop in loops for point in loop]
    faces = [tuple(reversed(range(count)))]
    for row in range(len(loops) - 1):
        faces += [(row * count + i, row * count + (i + 1) % count,
                   (row + 1) * count + (i + 1) % count, (row + 1) * count + i)
                  for i in range(count)]
    faces.append(tuple((len(loops) - 1) * count + i for i in range(count)))
    return mesh(name, verts, faces, material, smooth=smooth, bevel=bevel, parent=root)


def _band(name, y, width, material, root):
    loops = [_skin_loop(y - width / 2, 0.0007), _skin_loop(y + width / 2, 0.0007)]
    faces = [(i, (i + 1) % 8, (i + 1) % 8 + 8, i + 8) for i in range(8)]
    mesh(name, loops[0] + loops[1], faces, material, parent=root)


def _fuselage(mats, root):
    _loft('Lancet long faceted shell', [_skin_loop(y) for y, _, _ in BODY],
          mats['paint'], root, bevel=0.0012)
    for y in (-0.603, 0.035):
        _band('narrow yellow identification band', y, 0.006, mats['warning'], root)
    for y in (-0.55, 0.086, 0.605):
        points = _skin_loop(y, 0.0005)
        tube('fine shell section joint', points + points[:1], 0.00045, mats['seam'], parent=root)
    for start, end in ((-0.55, -0.075), (0.095, 0.56)):
        outline = [(-0.035, start + 0.015), (-0.035, end - 0.015),
                   (-0.023, end), (0.023, end), (0.035, end - 0.015),
                   (0.035, start + 0.015), (0.023, start), (-0.023, start)]
        points = [(x, y, CENTRE_Z + _body_size(y)[1] + 0.0006) for x, y in outline]
        tube('top access panel seam', points + points[:1], 0.00045,
             mats['seam'], parent=root)
    for side in (-1, 1):
        for y in (-0.53, -0.42, -0.31, -0.2, -0.09, 0.12, 0.23, 0.34, 0.45, 0.56):
            x = side * _body_size(y)[0]
            cylinder('flush side fastener', (x, y, CENTRE_Z + 0.025),
                     (x + side * 0.001, y, CENTRE_Z + 0.025),
                     0.0018, mats['panel'], vertices=10, parent=root)
    # Two short black projections are clearly visible in the 2019 outdoor gallery.
    for y in (-0.43, 0.5):
        z = CENTRE_Z + _body_size(y)[1]
        cylinder('black aerial base', (0, y, z), (0, y, z + 0.0025),
                 0.018, mats['dark'], vertices=24, parent=root)
        cylinder('short black aerial cap', (0, y, z + 0.002), (0, y, z + 0.026),
                 0.0125, mats['dark'], vertices=24, parent=root)
        sphere('rounded aerial top', (0, y, z + 0.025), (0.0125, 0.0125, 0.003),
               mats['dark'], parent=root, segments=24, rings=8)


def _wing_stations(leading):
    # Broad nearly rectangular panels with clipped, softly rounded outer corners.
    return [(0.075, leading, 0.283, 0.023), (0.105, leading, 0.283, 0.019),
            (0.145, leading, 0.283, 0.014), (0.44, leading + 0.002, 0.28, 0.01),
            (0.475, leading + 0.009, 0.266, 0.007),
            (0.493, leading + 0.023, 0.238, 0.004),
            (0.5, leading + 0.038, 0.208, 0.001)]


def _wing_point(radius, y, normal, angle):
    c, s = math.cos(angle), math.sin(angle)
    return (radius * c - normal * s, y, CENTRE_Z + radius * s + normal * c)


def _wing(name, stations, angle, material, root):
    loops, steps = [], 14
    for radius, leading, chord, thickness in stations:
        loop = []
        for side, samples in ((1, range(steps + 1)), (-1, range(steps - 1, 0, -1))):
            for i in samples:
                t = (1 - math.cos(math.pi * i / steps)) / 2
                fullness = math.sin(math.pi * t) ** 0.65
                loop.append(_wing_point(radius, leading + chord * t,
                                        side * thickness * fullness / 2, angle))
        loops.append(loop)
    _loft(name, loops, material, root, smooth=True)


def _wing_panel_lines(stations, angle, mats, root):
    points = []
    for radius in (0.27, 0.34, 0.4, 0.44, 0.465):
        for a, b in zip(stations, stations[1:]):
            if a[0] <= radius <= b[0]:
                t = (radius - a[0]) / (b[0] - a[0])
                leading, chord, thickness = [a[i] + (b[i] - a[i]) * t for i in (1, 2, 3)]
                normal = thickness * math.sin(math.pi * 0.79) ** 0.65 / 2 + 0.0005
                points.append(_wing_point(radius, leading + chord * 0.79, normal, angle))
                break
    tube('subtle outer wing panel line', points, 0.0004, mats['seam'], parent=root)


def _wings(mats, root):
    # Both stations keep the original equal-size X silhouette, unlike the later 51-E.
    for label, leading in (('forward', -0.305), ('aft', 0.355)):
        stations = _wing_stations(leading)
        for i in range(4):
            angle = math.pi / 4 + i * math.pi / 2
            _wing(f'Lancet {label} X wing {i + 1}', stations, angle, mats['paint'], root)
            _wing_panel_lines(stations, angle, mats, root)


def _nose(mats, root):
    cylinder('dark nose collar', (0, -0.665, CENTRE_Z), (0, -0.706, CENTRE_Z),
             0.073, mats['dark'], vertices=48, parent=root)
    # The photographed lower face slopes aft beneath a fuller rounded upper cap.
    sections = [(-0.701, 0.071, 0.068, 0.7, 0), (-0.711, 0.0735, 0.071, 0.7, 0.025),
                (-0.724, 0.077, 0.075, 0.7, 0.065), (-0.739, 0.079, 0.077, 0.7, 0.11),
                (-0.752, 0.0785, 0.0755, 0.7, 0.17), (-0.765, 0.076, 0.071, 0.699, 0.25),
                (-0.778, 0.0705, 0.064, 0.696, 0.34), (-0.789, 0.063, 0.056, 0.692, 0.46),
                (-0.8, 0.054, 0.047, 0.687, 0.61)]
    loops = []
    for y, width, height, z, tilt in sections:
        loops.append([(width * math.cos(i * math.tau / 48),
                       y - height * math.sin(i * math.tau / 48) * math.sin(tilt),
                       z + height * math.sin(i * math.tau / 48) * math.cos(tilt))
                      for i in range(48)])
    _loft('rounded sensor housing', loops, mats['paint'], root, smooth=True)
    # A dark optical face is visible outdoors; exhibition photos show protective covers.
    for name, width, height, offset, material in (
            ('sensor window gasket', 0.053, 0.046, 0.002, mats['dark']),
            ('front dark optical window', 0.049, 0.042, 0.0045, mats['lens'])):
        centre = (0, -0.8 - math.cos(0.61) * offset, 0.687 - math.sin(0.61) * offset)
        window = sphere(name, centre, (width, 0.0015, height), material,
                        parent=root, segments=40, rings=16)
        window.rotation_euler.x = 0.61
    for side in (-1, 1):
        cylinder('small nose pivot', (side * 0.072, -0.69, 0.7),
                 (side * 0.075, -0.69, 0.7), 0.0055, mats['metal'],
                 vertices=16, parent=root)


def _rear_cover(mats, root):
    _band('narrow red tail identification band', 0.672, 0.008, mats['marking_red'], root)
    cylinder('external rear motor cover', (0, 0.68, CENTRE_Z), (0, 0.787, CENTRE_Z),
             0.047, mats['dark'], vertices=40, radius2=0.037, parent=root)
    cylinder('rear mounting ring', (0, 0.681, CENTRE_Z), (0, 0.687, CENTRE_Z),
             0.049, mats['panel'], vertices=40, parent=root)
    # Shallow outer access plate and visible screws, with no internal mechanisms.
    plate = box('rear cover access plate', (0, 0.625, 0.758), (0.067, 0.082, 0.0025),
                mats['metal'], bevel=0.0012, parent=root)
    plate.rotation_euler.x = -0.2
    for x in (-0.026, 0.026):
        for y in (0.596, 0.649):
            z = 0.758 - (y - 0.625) * 0.2
            cylinder('access plate screw', (x, y, z), (x, y, z + 0.002),
                     0.0019, mats['dark'], vertices=10, parent=root)


def _propeller(mats, root):
    prop = bpy.data.objects.new('propeller', None)
    bpy.context.collection.objects.link(prop)
    prop.parent = root
    prop.location = (0, 0.806, CENTRE_Z)
    cylinder('pusher hub', (0, -0.018, 0), (0, 0.011, 0), 0.016,
             mats['metal'], vertices=24, parent=prop)
    cylinder('pusher centre nut', (0, 0.011, 0), (0, 0.016, 0), 0.009,
             mats['metal'], vertices=6, parent=prop)
    outline = [(0.012, -0.007), (0.045, -0.014), (0.115, -0.025),
               (0.171, -0.018), (0.188, -0.005), (0.179, 0.008),
               (0.112, 0.02), (0.041, 0.014), (0.012, 0.007)]
    for angle in (0.35, 0.35 + math.pi):
        c, s = math.cos(angle), math.sin(angle)
        loops = []
        for side in (-1, 1):
            loops.append([(r * c - w * s, w * 0.25 + side * 0.0018, r * s + w * c)
                          for r, w in outline])
        _loft('two-blade rear pusher', loops, mats['panel'], prop, bevel=0.0007)
    return prop


def build_lancet(materials, root):
    """Build the original equal-X Lancet-3 study, without a launcher or internals."""
    _fuselage(materials, root)
    _wings(materials, root)
    _nose(materials, root)
    _rear_cover(materials, root)
    return {'propeller': _propeller(materials, root)}

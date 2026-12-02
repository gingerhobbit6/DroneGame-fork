"""Original visual study of Apache equipment, with no simulated weapon behaviour.

All dimensions are approximate visual proportions in metres. Blender axes are X
across the aircraft, Y towards its tail and Z upwards. Rotor vertices stay local
to their named empties so the exported GLB can animate them independently.
"""

import math

import bpy

from apache_primitives import box, cylinder, mesh, sphere, tube


def _empty(name, location, root):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = root
    obj.location = location
    return obj


def _turn(point, angle):
    x, y, z = point
    c, s = math.cos(angle), math.sin(angle)
    return (c * x - s * y, s * x + c * y, z)


def _blade(name, outline, thickness, mat, parent, angle=0, tail=False):
    """Extrude a swept outline into a thin solid airfoil-like blade."""
    points = [(x, y, z + side * thickness / 2)
              for side in (-1, 1) for x, y, z in outline]
    points = [_turn(point, angle) for point in points]
    if tail:
        points = [(z, x, y) for x, y, z in points]
    n = len(outline)
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, n * 2))]
    faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return mesh(name, points, faces, mat, bevel=0.008, parent=parent)


def _main_rotor(mats, root):
    rotor = _empty('main_rotor', (0, 0, 3.65), root)
    cylinder('rotor mast', (0, 0, 3.02), (0, 0, 3.78), 0.12, mats['metal'],
             vertices=24, parent=root)
    cylinder('swashplate', (0, 0, 3.28), (0, 0, 3.36), 0.39, mats['dark'],
             vertices=32, parent=root)
    cylinder('swashplate rim', (0, 0, 3.34), (0, 0, 3.37), 0.4, mats['metal'],
             vertices=32, parent=root)
    sphere('main rotor hub', (0, 0, 0), (0.32, 0.32, 0.15), mats['dark'], parent=rotor)
    for index in range(4):
        a = math.radians(24 + 90 * index)
        spin = lambda point: _turn(point, a)
        cylinder('blade grip', spin((0.18, 0, 0)), spin((0.92, 0, 0.04)),
                 0.095, mats['metal'], parent=rotor)
        box_obj = box('blade root cuff', spin((0.8, 0, 0.03)), (0.42, 0.25, 0.14),
                      mats['dark'], bevel=0.025, parent=rotor)
        box_obj.rotation_euler.z = a
        cylinder('pitch link', spin((0.32, -0.2, -0.3)), spin((0.82, -0.15, 0.03)),
                 0.025, mats['metal'], vertices=12, parent=rotor)
        cylinder('blade bolt', spin((0.78, 0, -0.07)), spin((0.78, 0, 0.14)),
                 0.055, mats['edge'], vertices=12, parent=rotor)
        outline = [(0.9, -0.14, 0.03), (1.45, -0.22, 0.05),
                   (6.7, -0.24, -0.02), (7.3, -0.43, -0.08),
                   (7.3, -0.08, -0.04), (6.7, 0.19, 0.02),
                   (1.45, 0.2, 0.1), (0.9, 0.13, 0.07)]
        _blade('main rotor blade', outline, 0.036, mats['dark'], rotor, a)
        tube('blade leading edge', [spin((1.5, 0.205, 0.085)),
                                   spin((6.7, 0.195, 0.03)), spin((7.27, -0.075, -0.035))],
             0.012, mats['edge'], parent=rotor)
        stripe = [(6.8, -0.28, 0.009), (6.88, -0.305, 0.001),
                  (6.88, 0.115, 0.033), (6.8, 0.155, 0.039)]
        _blade('blade tip marking', stripe, 0.006, mats['stencil'], rotor, a)
    cylinder('radar pedestal', (0, 0, 3.8), (0, 0, 4.18), 0.12,
             mats['metal'], vertices=24, parent=root)
    cylinder('radar underside', (0, 0, 4.12), (0, 0, 4.22), 0.48,
             mats['panel'], vertices=48, radius2=0.63, parent=root)
    # A rounded drum with a broad flat crown, rather than an oversized ellipsoid.
    profile = [(4.17, 0.55), (4.2, 0.64), (4.26, 0.69),
               (4.37, 0.69), (4.45, 0.64), (4.48, 0.54)]
    segments = 48
    vertices = [(r * math.cos(i * math.tau / segments),
                 r * math.sin(i * math.tau / segments), z)
                for z, r in profile for i in range(segments)]
    faces = [tuple(reversed(range(segments)))]
    for row in range(len(profile) - 1):
        faces += [(row * segments + i, row * segments + (i + 1) % segments,
                   (row + 1) * segments + (i + 1) % segments,
                   (row + 1) * segments + i) for i in range(segments)]
    faces.append(tuple((len(profile) - 1) * segments + i for i in range(segments)))
    mesh('Longbow radar fairing', vertices, faces, mats['paint'], smooth=True, parent=root)
    ring = [(0.684 * math.cos(a * math.tau / 64),
             0.684 * math.sin(a * math.tau / 64), 4.25) for a in range(65)]
    tube('radome seam', ring, 0.009, mats['panel'], parent=root)
    return rotor


def _tail_rotor(mats, root):
    rotor = _empty('tail_rotor', (-0.44, 8.15, 2.55), root)
    cylinder('tail rotor axle', (0.14, 8.15, 2.55), (-0.54, 8.15, 2.55),
             0.085, mats['metal'], vertices=20, parent=root)
    sphere('tail rotor cap', (-0.055, 0, 0), (0.11, 0.17, 0.17),
           mats['panel'], parent=rotor)
    for degrees in (12, 67, 192, 247):
        a = math.radians(degrees)
        outline = [(0.13, -0.07, -0.015), (0.4, -0.095, -0.015),
                   (1.35, -0.13, -0.01), (1.35, 0.09, 0.02),
                   (0.4, 0.105, 0.025), (0.13, 0.07, 0.01)]
        _blade('tail rotor blade', outline, 0.024, mats['dark'], rotor, a, tail=True)
        cap = [(1.22, -0.125, 0.011), (1.34, -0.13, 0.011),
               (1.34, 0.09, 0.041), (1.22, 0.092, 0.041)]
        _blade('tail rotor tip marking', cap, 0.006, mats['stencil'], rotor, a, tail=True)
    return rotor


def _wheel(name, centre, radius, width, mats, root):
    bpy.ops.mesh.primitive_torus_add(major_segments=32, minor_segments=12,
                                    location=centre, rotation=(0, math.pi / 2, 0),
                                    major_radius=radius * 0.72, minor_radius=radius * 0.28)
    tyre = bpy.context.object
    tyre.name = name + ' tyre'
    tyre.parent = root
    tyre.scale.z = width / (radius * 0.56)
    tyre.data.materials.append(mats['rubber'])
    for face in tyre.data.polygons:
        face.use_smooth = True
    x, y, z = centre
    cylinder(name + ' hub', (x - width * 0.45, y, z), (x + width * 0.45, y, z),
             radius * 0.48, mats['panel'], vertices=24, parent=root)
    for side in (-1, 1):
        end = x + side * width * 0.47
        cylinder(name + ' axle cap', (end, y, z), (end + side * 0.026, y, z),
                 radius * 0.22, mats['metal'], vertices=16, parent=root)
        for index in range(8):
            a = index * math.tau / 8
            yy, zz = y + radius * 0.33 * math.cos(a), z + radius * 0.33 * math.sin(a)
            cylinder(name + ' hub fastener', (end, yy, zz), (end + side * 0.014, yy, zz),
                     radius * 0.038, mats['metal'], vertices=8, parent=root)
    # Aircraft tyres have fine circumferential grooves, not off-road tread blocks.
    for offset in (-0.2, 0, 0.2):
        r = radius * (0.72 + 0.28 * math.sqrt(1 - (offset * 2) ** 2))
        points = [(x + width * offset, y + r * math.cos(i * math.tau / 64),
                   z + r * math.sin(i * math.tau / 64)) for i in range(65)]
        tube(name + ' tyre groove', points, radius * 0.008, mats['dark'], parent=root)


def _landing_gear(mats, root):
    for side in (-1, 1):
        axle = (side * 1.42, -1.3, 0.43)
        _wheel('main wheel', axle, 0.43, 0.25, mats, root)
        cylinder('main oleo upper', (side * 0.83, -0.87, 1.5),
                 (side * 1.15, -1.1, 0.91), 0.075, mats['paint'], parent=root)
        cylinder('main oleo piston', (side * 1.15, -1.1, 0.92),
                 (side * 1.36, -1.27, 0.44), 0.045, mats['metal'], parent=root)
        cylinder('gear brace', (side * 0.85, 0.1, 1.22),
                 (side * 1.3, -1.26, 0.49), 0.043, mats['paint'], parent=root)
        cylinder('main wheel axle', (side * 1.25, -1.3, 0.43),
                 (side * 1.55, -1.3, 0.43), 0.06, mats['metal'], parent=root)
        tube('brake hose', [(side * 0.87, -0.88, 1.44), (side * 1.22, -1.2, 0.78),
                           (side * 1.3, -1.39, 0.48)], 0.013, mats['rubber'], parent=root)
        tube('crew step', [(side * 0.7, -2.7, 1.35), (side * 1.0, -2.7, 1.0),
                          (side * 1.0, -1.9, 1.0), (side * 0.8, -1.9, 1.35)],
             0.027, mats['metal'], parent=root)
    _wheel('tail wheel', (0, 7.4, 0.25), 0.25, 0.16, mats, root)
    cylinder('tail gear strut', (0, 7.1, 1.05), (0, 7.3, 0.65), 0.055,
             mats['paint'], parent=root)
    for side in (-1, 1):
        tube('tail wheel fork', [(0, 7.3, 0.68), (side * 0.12, 7.42, 0.45),
                                (side * 0.12, 7.4, 0.25)], 0.035, mats['metal'], parent=root)


def _stores(mats, root):
    for side in (-1, 1):
        x = side * 2.35
        box('outer store pylon', (x, -0.1, 1.57), (0.16, 0.73, 0.32),
            mats['panel'], bevel=0.025, parent=root)
        cylinder('rocket pod casing', (x, -1.2, 1.21), (x, 0.35, 1.21),
                 0.265, mats['paint'], vertices=32, parent=root)
        for y in (-0.97, 0.12):
            cylinder('pod band', (x, y - 0.025, 1.21), (x, y + 0.025, 1.21),
                     0.269, mats['edge'], vertices=32, parent=root)
        cylinder('pod front rim', (x, -1.215, 1.21), (x, -1.17, 1.21),
                 0.268, mats['metal'], vertices=32, parent=root)
        cylinder('pod face', (x, -1.22, 1.21), (x, -1.216, 1.21),
                 0.252, mats['panel'], vertices=32, parent=root)
        holes = [(0, 0)]
        holes += [(0.085 * math.cos(k * math.tau / 6),
                   0.085 * math.sin(k * math.tau / 6)) for k in range(6)]
        holes += [(0.17 * math.cos(k * math.tau / 12),
                   0.17 * math.sin(k * math.tau / 12)) for k in range(12)]
        for dx, dz in holes:
            cylinder('pod recessed opening', (x + dx, -1.227, 1.21 + dz),
                     (x + dx, -1.221, 1.21 + dz), 0.032, mats['dark'],
                     vertices=12, parent=root)
        for dx in (-0.14, 0.14):
            for z in (0.9, 1.2):
                xx = side * 1.69 + dx
                cylinder('display missile body', (xx, -1.29, z), (xx, 0.31, z),
                         0.072, mats['panel'], vertices=16, parent=root)
                sphere('display missile nose', (xx, -1.31, z), (0.071, 0.17, 0.071),
                       mats['dark'], parent=root, segments=16, rings=8)
                for yy in (-0.97, 0.08):
                    for quarter in range(4):
                        a = quarter * math.pi / 2 + math.pi / 4
                        v = [(xx + r * math.cos(a), y, z + r * math.sin(a))
                             for r, y in [(0.065, yy - 0.1), (0.18, yy + 0.03),
                                          (0.18, yy + 0.14), (0.065, yy + 0.14)]]
                        mesh('display missile fin', v, [(0, 1, 2, 3)], mats['dark'], parent=root)
                box('missile rail', (xx, -0.18, z + 0.10), (0.045, 1.32, 0.05),
                    mats['metal'], bevel=0.006, parent=root)
        box('inner store rack', (side * 1.69, -0.18, 1.44), (0.44, 0.7, 0.18),
            mats['panel'], bevel=0.02, parent=root)


def _nose_equipment(mats, root):
    # The E-model's sensor group is a wide asymmetric assembly with flat optical
    # faces. Its outer silhouette is much broader than a cluster of small spheres.
    cylinder('sensor transverse gimbal', (-0.58, -4.86, 1.7), (0.58, -4.86, 1.7),
             0.27, mats['paint'], vertices=24, parent=root)
    cylinder('round sensor housing', (-0.28, -4.83, 1.69), (-0.28, -5.26, 1.69),
             0.31, mats['panel'], vertices=12, parent=root)
    cylinder('round sensor surround', (-0.28, -5.25, 1.69), (-0.28, -5.29, 1.69),
             0.278, mats['paint'], vertices=32, parent=root)
    cylinder('round optical gasket', (-0.28, -5.291, 1.69), (-0.28, -5.306, 1.69),
             0.239, mats['dark'], vertices=32, parent=root)
    cylinder('round optical pane', (-0.28, -5.308, 1.69), (-0.28, -5.312, 1.69),
             0.215, mats['lens'], vertices=32, parent=root)
    box('rectangular sensor housing', (0.31, -4.99, 1.7), (0.53, 0.57, 0.56),
        mats['paint'], bevel=0.09, parent=root)
    box('rectangular optical gasket', (0.31, -5.279, 1.7), (0.433, 0.024, 0.435),
        mats['dark'], bevel=0.045, parent=root)
    box('rectangular optical pane', (0.31, -5.295, 1.7), (0.365, 0.009, 0.355),
        mats['lens'], bevel=0.025, parent=root)
    for side in (-1, 1):
        cylinder('sensor side trunnion', (side * 0.54, -4.86, 1.7),
                 (side * 0.64, -4.86, 1.7), 0.17, mats['panel'], vertices=24, parent=root)
        cylinder('sensor pivot cover', (side * 0.64, -4.86, 1.7),
                 (side * 0.658, -4.86, 1.7), 0.11, mats['paint'], vertices=24, parent=root)
    cylinder('upper sensor pedestal', (0, -4.74, 2.04), (0, -4.74, 2.16),
             0.19, mats['panel'], vertices=24, parent=root)
    box('upper navigation sensor housing', (0, -4.82, 2.23), (0.65, 0.43, 0.25),
        mats['panel'], bevel=0.085, parent=root)
    box('upper navigation sensor gasket', (0, -5.04, 2.22), (0.49, 0.018, 0.15),
        mats['dark'], bevel=0.03, parent=root)
    box('upper navigation sensor pane', (0, -5.052, 2.22), (0.41, 0.008, 0.105),
        mats['lens'], bevel=0.018, parent=root)
    cylinder('chin turntable', (0, -3.25, 1.15), (0, -3.25, 0.99),
             0.28, mats['panel'], vertices=24, parent=root)
    cylinder('chin cross-axis', (-0.28, -3.3, 0.92), (0.28, -3.3, 0.92),
             0.14, mats['dark'], vertices=20, parent=root)
    box('chin mechanism', (0, -3.48, 0.79), (0.32, 0.64, 0.23),
        mats['dark'], bevel=0.035, parent=root)
    cylinder('decorative barrel', (0, -3.73, 0.8), (0, -4.55, 0.8),
             0.043, mats['metal'], vertices=16, parent=root)
    cylinder('barrel end', (0, -4.49, 0.8), (0, -4.57, 0.8),
             0.06, mats['dark'], vertices=16, parent=root)
    for side in (-1, 1):
        tube('chin gimbal cradle', [(side * 0.24, -3.18, 1.05),
                                   (side * 0.28, -3.3, 0.88),
                                   (side * 0.2, -3.7, 0.72),
                                   (side * 0.16, -3.76, 0.8)],
             0.055, mats['panel'], parent=root)
        cylinder('chin exposed pivot', (side * 0.25, -3.3, 0.92),
                 (side * 0.3, -3.3, 0.92), 0.1, mats['edge'], vertices=16, parent=root)


def build_equipment(mats, root):
    """Add aircraft equipment and return the two independently driven rotor nodes."""
    main = _main_rotor(mats, root)
    tail = _tail_rotor(mats, root)
    _landing_gear(mats, root)
    _stores(mats, root)
    _nose_equipment(mats, root)
    return {'main_rotor': main, 'tail_rotor': tail}

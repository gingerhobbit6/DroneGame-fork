"""Original Orlan-10 exterior study, with photographed proportions approximated.

Reference dimensions: https://war-sanctions.gur.gov.ua/en/uav/207/ (3.1 x 1.8 m).
Photo references: Wikimedia Orlan-10 (1).jpg (Mil.ru, 2020) and Orlan-10 UAV
Army-2022 2022-08-20 2287/2288.jpg (Mike1979 Russia). Photos are references only,
never textures. Geometry is an exterior game asset, not an engineering model.
Blender coordinates: X lateral, Y aft, Z up. The nose propeller turns about Y.
"""

import math

import bpy
import bmesh
from mathutils import Vector

from apache_primitives import box, cylinder, mesh, sphere, tube


def _body(mats, root):
    """Broad high-nosed cowling blends into the slim low tail boom."""
    sections = [(-0.84, 0.102, 0.678, 0.137), (-0.81, 0.132, 0.674, 0.165),
                (-0.71, 0.154, 0.669, 0.178), (-0.5, 0.166, 0.66, 0.18),
                (-0.29, 0.164, 0.651, 0.174), (-0.08, 0.15, 0.644, 0.16),
                (0.14, 0.132, 0.631, 0.133), (0.36, 0.098, 0.611, 0.096),
                (0.55, 0.062, 0.602, 0.059), (0.75, 0.036, 0.592, 0.034),
                (0.91, 0.022, 0.588, 0.023)]
    segments = 40
    vertices = []
    for y, width, z, height in sections:
        for i in range(segments):
            angle = i * math.tau / segments
            # A softly squared lower pod, rather than a pointed model-aircraft nose.
            x = width * math.copysign(abs(math.cos(angle)) ** 0.83, math.cos(angle))
            zz = z + height * math.copysign(abs(math.sin(angle)) ** 0.83, math.sin(angle))
            vertices.append((x, y, zz))
    faces = [tuple(reversed(range(segments)))]
    for row in range(len(sections) - 1):
        faces += [(row * segments + i, row * segments + (i + 1) % segments,
                   (row + 1) * segments + (i + 1) % segments,
                   (row + 1) * segments + i) for i in range(segments)]
    faces.append(tuple((len(sections) - 1) * segments + i for i in range(segments)))
    obj = mesh('Orlan moulded fuselage', vertices, faces, mats['paint'], smooth=True, parent=root)
    modifier = obj.modifiers.new('Smooth composite shell', 'SUBSURF')
    modifier.levels = 1
    modifier.render_levels = 1
    return obj


def _wing(name, stations, side, mat, root):
    """Closed visual wing sections with a rounded leading edge and thin trailing edge."""
    points, steps = [], 16
    for x, leading, chord, z, thickness in stations:
        for half, samples in ((1, range(steps + 1)), (-1, range(steps - 1, 0, -1))):
            for i in samples:
                t = (1 - math.cos(math.pi * i / steps)) / 2
                fullness = math.sin(math.pi * t) ** 0.65
                camber = thickness * 0.12 * math.sin(math.pi * t)
                height = thickness * (0.65 if half == 1 else -0.35) * fullness
                points.append((side * x, leading + chord * t, z + camber + height))
    count = steps * 2
    faces = [tuple(reversed(range(count)))]
    for row in range(len(stations) - 1):
        faces += [(row * count + i, row * count + (i + 1) % count,
                   (row + 1) * count + (i + 1) % count,
                   (row + 1) * count + i) for i in range(count)]
    faces.append(tuple((len(stations) - 1) * count + i for i in range(count)))
    return mesh(name, points, faces, mat, smooth=True, parent=root)


def _lifting_surfaces(mats, root):
    main = [(0, -0.28, 0.36, 0.816, 0.045), (0.18, -0.28, 0.36, 0.816, 0.045),
            (0.57, -0.266, 0.347, 0.825, 0.039), (1.25, -0.24, 0.3, 0.848, 0.031),
            (1.48, -0.223, 0.267, 0.86, 0.023), (1.53, -0.201, 0.224, 0.862, 0.015),
            (1.55, -0.17, 0.16, 0.864, 0.006)]
    tail = [(0, 0.66, 0.25, 0.603, 0.017), (0.25, 0.69, 0.22, 0.605, 0.015),
            (0.43, 0.731, 0.177, 0.607, 0.011), (0.46, 0.765, 0.12, 0.607, 0.004)]
    for side in (-1, 1):
        _wing('Orlan main wing', main, side, mats['paint'], root)
        _wing('Orlan low tailplane', tail, side, mats['paint'], root)
        # Detachable wing joint and narrow control-surface gaps visible in photographs.
        tube('wing section joint', [(side * 0.57, -0.266, 0.826),
                                   (side * 0.57, -0.18, 0.851),
                                   (side * 0.57, -0.05, 0.85),
                                   (side * 0.57, 0.08, 0.825)],
             0.001, mats['seam'], parent=root)
        tube('aileron hinge', [(side * 0.72, 0.008, 0.85), (side * 1.42, -0.018, 0.876)],
             0.00085, mats['seam'], parent=root)
        for x, y, z in [(0.72, 0.008, 0.85), (1.42, -0.018, 0.876)]:
            tube('aileron end gap', [(side * x, y, z), (side * x, y + 0.057, z - 0.015)],
                 0.00085, mats['seam'], parent=root)
        tube('elevator hinge', [(side * 0.07, 0.858, 0.61), (side * 0.41, 0.87, 0.614)],
             0.0008, mats['seam'], parent=root)
        for x in (0.38, 1.04):
            box('flush aileron hinge fitting', (side * x, 0.074 - x * 0.023, 0.837 + x * 0.023),
                (0.025, 0.012, 0.003), mats['panel'], bevel=0.001, parent=root)
    outline = [(0.44, 0.628), (0.54, 0.7), (0.77, 1.055),
               (0.82, 1.075), (0.906, 1.075), (0.912, 0.592)]
    verts = [(x, y, z) for x in (-0.009, 0.009) for y, z in outline]
    n = len(outline)
    faces = [tuple(reversed(range(n))), tuple(range(n, n * 2))]
    faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    mesh('Orlan swept vertical tail', verts, faces, mats['paint'], bevel=0.004, parent=root)
    for side in (-1, 1):
        tube('rudder hinge', [(side * 0.01, 0.859, 1.063), (side * 0.01, 0.87, 0.615)],
             0.001, mats['seam'], parent=root)
        box('tail identification patch', (side * 0.0105, 0.842, 1.012), (0.001, 0.034, 0.061),
            mats['panel'], bevel=0.0003, parent=root)


def _shell_details(mats, root):
    for y, w, z, h in [(-0.39, 0.165, 0.656, 0.178), (0.48, 0.076, 0.605, 0.073)]:
        points = []
        for i in range(65):
            a = i * math.tau / 64
            xx = w * math.copysign(abs(math.cos(a)) ** 0.83, math.cos(a))
            zz = z + h * math.copysign(abs(math.sin(a)) ** 0.83, math.sin(a))
            points.append((xx, y, zz))
        tube('fuselage service joint', points, 0.0012, mats['seam'], parent=root)
    for side in (-1, 1):
        # Flush access panels and their few actual-scale fasteners, not decorative rivet rows.
        x = side * 0.165
        outline = [(x, -0.365, 0.59), (x, -0.355, 0.73), (x, -0.17, 0.735),
                   (x, -0.153, 0.6), (x, -0.365, 0.59)]
        tube('forward access hatch seam', outline, 0.0013, mats['seam'], parent=root)
        for y, z in [(-0.346, 0.605), (-0.34, 0.719), (-0.181, 0.719), (-0.175, 0.612)]:
            cylinder('recessed panel screw', (x, y, z), (x + side * 0.0015, y, z),
                     0.003, mats['metal'], vertices=10, parent=root)
        for i in range(7):
            yy, zz = -0.29, 0.63 + i * 0.009
            box('side louvre recess', (x + side * 0.001, yy, zz), (0.0015, 0.06, 0.004),
                mats['dark'], bevel=0.0008, parent=root)
            box('side louvre lip', (x + side * 0.002, yy, zz + 0.002), (0.002, 0.059, 0.0017),
                mats['panel'], bevel=0.0005, parent=root)
        tube('lower payload panel', [(side * 0.144, -0.13, 0.553),
                                     (side * 0.127, 0.12, 0.545),
                                     (side * 0.1, 0.3, 0.55)],
             0.0011, mats['seam'], parent=root)
        box('small side label', (x + side * 0.001, -0.31, 0.575), (0.001, 0.045, 0.018),
            mats['stencil'], bevel=0.0002, parent=root)
        for y, z in [(-0.44, 0.807), (-0.44, 0.566)]:
            cylinder('cowling screw', (side * 0.112, y, z), (side * 0.114, y, z),
                     0.003, mats['metal'], vertices=10, parent=root)
    box('upper access latch', (0, -0.48, 0.842), (0.045, 0.028, 0.007),
        mats['panel'], bevel=0.003, parent=root)
    cylinder('small top cap', (0, -0.375, 0.829), (0, -0.375, 0.852),
             0.021, mats['dark'], vertices=24, parent=root)
    # Fine external aerials are cosmetic; exact fit varies between aircraft.
    tube('upper short antenna', [(0.055, 0.15, 0.752), (0.06, 0.2, 0.865)],
         0.0015, mats['dark'], parent=root)
    # Forward underside position approximates the MoD flight photo; fit varies.
    tube('forward underside aerial', [(0, -0.64, 0.493), (0, -0.64, 0.404)],
         0.0015, mats['dark'], parent=root)


def _outward_normals(obj):
    data = bmesh.new()
    data.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(data, faces=list(data.faces))
    data.to_mesh(obj.data)
    data.free()


def _cowling_aperture(shell, centre, radii, axis, outward, mats, root):
    """Cut a shallow rounded opening and line it with a dark visual cavity.

    Sampling the existing skin keeps the mouth flush with the curved cowling.
    All geometry behind it is a shallow scenic insert, not engine internals.
    """
    plane_axes = [i for i in range(3) if i != axis]
    perimeter, count = [], 48
    direction = Vector((0, 0, 0))
    direction[axis] = -outward
    for i in range(count):
        a = i * math.tau / count
        point = Vector(centre)
        for coordinate, value, radius in zip(plane_axes, (math.cos(a), math.sin(a)), radii):
            point[coordinate] += radius * math.copysign(abs(value) ** 0.73, value)
        point[axis] = outward * 2
        hit, location, _, _ = shell.ray_cast(point, direction)
        if not hit:
            raise ValueError('Cowling aperture lies outside the modelled shell')
        perimeter.append(tuple(location))
    outer = centre[axis] + outward * 0.15
    inner = centre[axis] - outward * 0.065
    vertices = []
    for depth in (outer, inner):
        for point in perimeter:
            p = list(point)
            p[axis] = depth
            vertices.append(p)
    faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
    sides = [(i, (i + 1) % count, (i + 1) % count + count, i + count) for i in range(count)]
    faces += sides
    cutter = mesh('temporary cowling aperture cutter', vertices, faces, None)
    _outward_normals(cutter)
    bpy.context.view_layer.objects.active = shell
    modifier = shell.modifiers.new('Recessed cowling opening', 'BOOLEAN')
    modifier.operation = 'DIFFERENCE'
    modifier.solver = 'EXACT'
    modifier.object = cutter
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    cutter_mesh = cutter.data
    bpy.data.objects.remove(cutter, do_unlink=True)
    bpy.data.meshes.remove(cutter_mesh)
    # Axial offsets alone leave the sleeve walls coplanar with the Boolean cut.
    # Give the lining radial clearance as well, avoiding z-fighting in the GLB.
    lining = []
    for back in (False, True):
        for point in perimeter:
            p = list(point)
            for coordinate, radius in zip(plane_axes, radii):
                scale = 1 - 0.002 / radius
                p[coordinate] = centre[coordinate] + (point[coordinate] - centre[coordinate]) * scale
            p[axis] = inner + outward * 0.004 if back else point[axis] - outward * 0.003
            lining.append(p)
    mesh('dark recessed cowling cavity', lining, sides + [tuple(range(count, count * 2))],
         mats['dark'], parent=root)


def _nose(mats, root, shell):
    bpy.context.view_layer.objects.active = shell
    for modifier in list(shell.modifiers):
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    _outward_normals(shell)
    cylinder('propeller shaft surround', (0, -0.845, 0.783), (0, -0.871, 0.783),
             0.051, mats['dark'], vertices=32, parent=root)
    _cowling_aperture(shell, (0, -0.84, 0.615), (0.037, 0.057), 1, -1, mats, root)
    for side in (-1, 1):
        _cowling_aperture(shell, (side * 0.15, -0.594, 0.611), (0.052, 0.077),
                          0, side, mats, root)
        cylinder('recessed decorative cylinder', (side * 0.096, -0.588, 0.596),
                 (side * 0.157, -0.588, 0.596), 0.023, mats['panel'], vertices=24, parent=root)
        for depth in (0.106, 0.117, 0.128):
            cylinder('decorative cylinder ridge', (side * depth, -0.588, 0.596),
                     (side * (depth + 0.003), -0.588, 0.596), 0.026, mats['dark'],
                     vertices=24, parent=root)
        cylinder('small side collar', (side * 0.154, -0.588, 0.596),
                 (side * 0.164, -0.588, 0.596), 0.013, mats['metal'], vertices=20, parent=root)
        cylinder('side collar opening', (side * 0.165, -0.588, 0.596),
                 (side * 0.166, -0.588, 0.596), 0.008, mats['dark'], vertices=16, parent=root)
    cylinder('underside optical surround', (0, -0.1, 0.493), (0, -0.1, 0.478),
             0.041, mats['panel'], vertices=24, parent=root)
    cylinder('underside optical pane', (0, -0.1, 0.476), (0, -0.1, 0.474),
             0.032, mats['lens'], vertices=24, parent=root)


def _propeller(mats, root):
    prop = bpy.data.objects.new('propeller', None)
    bpy.context.collection.objects.link(prop)
    prop.parent = root
    prop.location = (0, -0.888, 0.783)
    cylinder('propeller boss', (0, -0.02, 0), (0, 0.02, 0), 0.026,
             mats['metal'], vertices=24, parent=prop)
    cylinder('propeller centre bolt', (0, -0.023, 0), (0, -0.028, 0), 0.012,
             mats['dark'], vertices=12, parent=prop)
    outline = [(0.021, -0.01), (0.09, -0.022), (0.19, -0.026),
               (0.235, -0.013), (0.242, 0.004), (0.213, 0.017),
               (0.1, 0.023), (0.021, 0.012)]
    for angle in (0.55, 0.55 + math.pi):
        c, s = math.cos(angle), math.sin(angle)
        verts = []
        for face in (-1, 1):
            for radial, width in outline:
                yy = width * 0.32 + face * 0.0023
                verts.append((c * radial + s * width, yy, -s * radial + c * width))
        n = len(outline)
        faces = [tuple(reversed(range(n))), tuple(range(n, n * 2))]
        faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        mesh('two-blade tractor propeller', verts, faces, mats['dark'], bevel=0.001,
             smooth=True, parent=prop)
    return prop


def build_orlan(materials, root):
    """Build a 3.1 m-span Orlan-10 exterior, with no invented landing gear."""
    shell = _body(materials, root)
    _lifting_surfaces(materials, root)
    _shell_details(materials, root)
    _nose(materials, root, shell)
    return {'propeller': _propeller(materials, root)}

"""Closed cab skins, cosmetic glazing and wheels for the DAF LF exterior study."""

import math

import bpy

from apache_primitives import cylinder, mesh


CAB_RINGS = [
    (.49, 1.04, -4.46, -2.55, .13),
    (1.20, 1.065, -4.48, -2.55, .14),
    (1.77, 1.065, -4.44, -2.55, .15),
    (2.59, 1.025, -4.235, -2.57, .14),
    (2.72, .995, -4.15, -2.62, .14),
    (2.79, .93, -4.04, -2.71, .16),
]


def outward(vertices, faces):
    """Correct closed-shell winding before the editable source is saved."""
    volume = 0
    for face in faces:
        a = vertices[face[0]]
        for i in range(1, len(face) - 1):
            b, c = vertices[face[i]], vertices[face[i + 1]]
            volume += sum(a[j] * (b[(j + 1) % 3] * c[(j + 2) % 3]
                          - b[(j + 2) % 3] * c[(j + 1) % 3]) for j in range(3))
    return [tuple(reversed(face)) for face in faces] if volume < 0 else faces


def local_material(name, colour, roughness=.4, metallic=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*colour, 1)
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*colour, 1)
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Metallic'].default_value = metallic
    return mat


def section(name, rings, mat, root, bevel=0, smooth=False):
    count = len(rings[0])
    vertices = [point for ring in rings for point in ring]
    faces = [tuple(reversed(range(count)))]
    for row in range(len(rings) - 1):
        faces += [(row * count + i, row * count + (i + 1) % count,
                   (row + 1) * count + (i + 1) % count, (row + 1) * count + i)
                  for i in range(count)]
    faces.append(tuple((len(rings) - 1) * count + i for i in range(count)))
    return mesh(name, vertices, outward(vertices, faces), mat, bevel=bevel,
                smooth=smooth, parent=root)


def cab_shape(z):
    for a, b in zip(CAB_RINGS, CAB_RINGS[1:]):
        if a[0] <= z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            return tuple(a[i] + (b[i] - a[i]) * t for i in range(1, 5))
    return CAB_RINGS[0][1:] if z < CAB_RINGS[0][0] else CAB_RINGS[-1][1:]


def front_y(x, z, offset=.012):
    width, front, _, radius = cab_shape(z)
    d = max(0, abs(x) - (width - radius))
    return front + radius - math.sqrt(max(0, radius * radius - d * d)) - offset


def side_x(side, y, z, offset=.012):
    width, front, rear, radius = cab_shape(z)
    d = max(0, front + radius - y, y - (rear - radius))
    return side * (width - radius + math.sqrt(max(0, radius * radius - d * d)) + offset)


def cab_shell(mats, root):
    rings = []
    for z, width, front, rear, radius in CAB_RINGS:
        ring = []
        for cx, cy, start in [(width - radius, front + radius, -90),
                               (width - radius, rear - radius, 0),
                               (-width + radius, rear - radius, 90),
                               (-width + radius, front + radius, 180)]:
            for i in range(9):
                a = math.radians(start + 90 * i / 8)
                ring.append((cx + radius * math.cos(a), cy + radius * math.sin(a), z))
        rings.append(ring)
    obj = section('Rounded LF day-cab exterior', rings, mats['paint'], root, smooth=True)
    cutter = cylinder('Temporary visible front wheel opening', (-1.5, -3.10, .50),
                      (1.5, -3.10, .50), .578, None, vertices=64)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    cut = obj.modifiers.new('Exterior wheel opening', 'BOOLEAN')
    cut.operation, cut.solver, cut.object = 'DIFFERENCE', 'EXACT', cutter
    bpy.ops.object.modifier_apply(modifier=cut.name)
    bpy.data.objects.remove(cutter, do_unlink=True)
    return obj


def front_panel(name, outline, mat, root, offset=.018):
    rings = [[(x, front_y(x, z, offset) + depth, z) for x, z in outline]
             for depth in (0, offset + .003)]
    return section(name, rings, mat, root, bevel=.002)


def front_glazing(name, width, bottom, top, radius, mat, root, offset):
    """Subdivided opaque glazing follows the curved closed front skin."""
    vertices, columns, rows = [], 33, 25
    for row in range(rows):
        z = bottom + (top - bottom) * row / (rows - 1)
        distance = max(0, radius - min(z - bottom, top - z))
        row_width = width - radius + math.sqrt(max(0, radius * radius - distance * distance))
        for col in range(columns):
            x = row_width * (-1 + 2 * col / (columns - 1))
            vertices.append((x, front_y(x, z, offset), z))
    faces = [(r * columns + c, r * columns + c + 1,
              (r + 1) * columns + c + 1, (r + 1) * columns + c)
             for r in range(rows - 1) for c in range(columns - 1)]
    obj = mesh(name, vertices, faces, mat, smooth=True, parent=root)
    solid = obj.modifiers.new('Closed shallow glazing', 'SOLIDIFY')
    solid.thickness, solid.offset = offset + .003, -1
    return obj


def side_panel(name, side, outline, mat, root, offset=.016):
    rings = [[(side_x(side, y, z, offset) + side * depth, y, z) for y, z in outline]
             for depth in (-offset - .003, 0)]
    return section(name, rings, mat, root, bevel=.003)


def flat_cylinder(name, a, b, radius, mat, root, vertices=32):
    obj = cylinder(name, a, b, radius, mat, vertices=vertices, parent=root)
    for polygon in obj.data.polygons:
        if len(polygon.vertices) > 4:
            polygon.use_smooth = False
    return obj


def _revolve(name, profile, mat, root, shift=0):
    count = 48
    vertices = [(x + shift, radius * math.sin(i * math.tau / count),
                 radius * math.cos(i * math.tau / count))
                for x, radius in profile for i in range(count)]
    faces = []
    for row in range(len(profile)):
        other = (row + 1) % len(profile)
        faces += [(row * count + i, row * count + (i + 1) % count,
                   other * count + (i + 1) % count, other * count + i) for i in range(count)]
    return mesh(name, vertices, outward(vertices, faces), mat, smooth=True, parent=root)


def road_wheel(name, position, side, dual, mats, root):
    """One X-axis pivot per axle end; rear dual tyres remain together."""
    pivot = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent, pivot.location = root, position
    pivot['axis'] = 'x'
    profile = [(-.128, .292), (-.143, .385), (-.133, .46), (-.105, .499),
               (.105, .499), (.133, .46), (.143, .385), (.128, .292)]
    for shift in (0, -side * .295) if dual else (0,):
        _revolve('Road tyre closed sidewall', profile, mats['rubber'], pivot, shift)
        for lateral in (-.078, 0, .078):
            _revolve('Fine circumferential road-tyre groove',
                     [(shift + lateral - .004, .498), (shift + lateral + .004, .498),
                      (shift + lateral + .004, .500), (shift + lateral - .004, .500)],
                     mats['dark'], pivot)
    face = side * .146
    flat_cylinder('Steel wheel closed disc', (face - side * .035, 0, 0),
                  (face, 0, 0), .287, mats['silver'], pivot, vertices=48)
    _revolve('Rolled silver wheel rim', [(face, .275), (face + side * .012, .292),
              (face + side * .019, .292), (face + side * .020, .277)], mats['silver'], pivot)
    for i in range(10):
        a = i * math.tau / 10
        y, z = .228 * math.sin(a), .228 * math.cos(a)
        flat_cylinder('Dark pressed-wheel vent', (face, y, z),
                      (face + side * .002, y, z), .027, mats['dark'], pivot, vertices=14)
        y, z = .145 * math.sin(a), .145 * math.cos(a)
        flat_cylinder('Wheel nut', (face, y, z), (face + side * .022, y, z),
                      .015, mats['metal'], pivot, vertices=6)
    flat_cylinder('Closed axle-end wheel hub', (face, 0, 0),
                  (face + side * (.040 if dual else .045), 0, 0),
                  .105, mats['silver'], pivot, vertices=32)
    return pivot


def roof_deflector(mats, root):
    rings = []
    for y, width, base, top in [(-4.06, .91, 2.73, 2.83), (-3.88, .98, 2.75, 2.98),
                               (-3.36, 1.04, 2.76, 3.32), (-2.61, 1.07, 2.69, 3.46)]:
        height = top - base
        rings.append([(-width, y, base), (-width, y, top - height * .22),
                      (-width * .83, y, top - height * .04), (0, y, top),
                      (width * .83, y, top - height * .04),
                      (width, y, top - height * .22), (width, y, base)])
    section('Swept white roof air deflector', rings, mats['paint'], root,
            bevel=.015, smooth=True)

"""Closed exterior panels and original cosmetic wheels for the Foxhound study."""

import math

import bpy
from mathutils import Vector

from apache_primitives import box, cylinder, mesh, tube
from hilux_parts import revolve


def closed_mesh(name, vertices, faces, mat, root, bevel=0, smooth=False):
    """Keep custom closed exterior meshes outward before export consolidation."""
    points = [Vector(v) for v in vertices]
    volume = sum(points[f[0]].dot(points[f[i]].cross(points[f[i + 1]]))
                 for f in faces for i in range(1, len(f) - 1)) / 6
    if volume < 0:
        faces = [tuple(reversed(face)) for face in faces]
    return mesh(name, vertices, faces, mat, bevel=bevel, smooth=smooth, parent=root)


def hull(name, rows, mat, root):
    """Join visible six-point body sections, without modelling internal structure."""
    vertices = []
    for y, low_width, low, shoulder_width, shoulder, roof_width, roof in rows:
        vertices += [(-low_width, y, low), (low_width, y, low),
                     (shoulder_width, y, shoulder), (roof_width, y, roof),
                     (-roof_width, y, roof), (-shoulder_width, y, shoulder)]
    faces = [tuple(reversed(range(6)))]
    for row in range(len(rows) - 1):
        faces += [(row * 6 + i, row * 6 + (i + 1) % 6,
                   (row + 1) * 6 + (i + 1) % 6, (row + 1) * 6 + i)
                  for i in range(6)]
    faces.append(tuple((len(rows) - 1) * 6 + i for i in range(6)))
    return closed_mesh(name, vertices, faces, mat, root, bevel=.007)


def panel(name, points, normal, depth, mat, root, bevel=.003):
    """Seat a closed thin detail against its known planar body surface."""
    offset = Vector(normal).normalized() * depth
    count = len(points)
    vertices = [tuple(Vector(p) - offset) for p in points] + list(points)
    faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
    faces += [(i, (i + 1) % count, (i + 1) % count + count, i + count)
              for i in range(count)]
    return closed_mesh(name, vertices, faces, mat, root, bevel=bevel)


def flat_cylinder(name, a, b, radius, mat, root, vertices=32):
    obj = cylinder(name, a, b, radius, mat, vertices=vertices, parent=root)
    for face in obj.data.polygons:
        if len(face.vertices) > 4:
            face.use_smooth = False
    return obj


def side_x(z):
    """Exact X coordinate of the cabin's upper planar flank."""
    return 1.03 - (z - 1.38) * .12 / .92


def side_panel(name, side, yz, mat, root, stand=.008, depth=.012):
    normal = Vector((side, 0, .12 / .92)).normalized()
    points = [tuple(Vector((side * side_x(z), y, z)) + normal * stand)
              for y, z in yz]
    return panel(name, points, normal, depth, mat, root)


def wheel(name, centre, side, mats, root):
    """An independent local-X wheel with visible tyre, dish and fixed hub covers."""
    pivot = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent, pivot.location = root, centre
    pivot["axis"] = "x"
    profile = [(-.152, .295), (-.170, .335), (-.170, .415), (-.153, .490),
               (-.115, .523), (0, .530), (.115, .523), (.153, .490),
               (.170, .415), (.170, .335), (.152, .295)]
    revolve("Foxhound original off-road tyre", profile, mats["rubber"], pivot)
    vertices, faces = [], []
    for index in range(48):
        for lane in (-1, 0, 1):
            start = len(vertices)
            phase = index * math.tau / 48 + (.018 if lane else 0)
            for radius in (.522, .540):
                for x, delta in [(lane * .09 - .039, -.041),
                                 (lane * .09 + .039, -.025),
                                 (lane * .09 + .039, .041),
                                 (lane * .09 - .039, .025)]:
                    angle = phase + delta
                    vertices.append((x, radius * math.sin(angle), radius * math.cos(angle)))
            faces += [tuple(start + i for i in f) for f in
                      [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
                       (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]]
    closed_mesh("Foxhound chequered tread", vertices, faces, mats["rubber"], pivot)
    face = side * .173
    flat_cylinder("Foxhound dark wheel recess", (face - side * .018, 0, 0),
                  (face, 0, 0), .299, mats["dark"], pivot, 64)
    flat_cylinder("Foxhound painted steel dish", (face - side * .003, 0, 0),
                  (face + side * .009, 0, 0), .281, mats["paint"], pivot, 64)
    revolve("Foxhound wheel rim lip", [(face, .279), (face + side * .014, .281),
            (face + side * .014, .301), (face, .304)], mats["panel"], pivot)
    for index in range(20):
        angle = index * math.tau / 20
        y, z = .264 * math.sin(angle), .264 * math.cos(angle)
        flat_cylinder("Foxhound rim fixing", (face + side * .009, y, z),
                      (face + side * .017, y, z), .008, mats["metal"], pivot, 6)
    for index in range(10):
        angle = index * math.tau / 10
        y, z = .195 * math.sin(angle), .195 * math.cos(angle)
        flat_cylinder("Foxhound opaque wheel recess mark", (face + side * .008, y, z),
                      (face + side * .011, y, z), .024, mats["dark"], pivot, 20)
        y, z = .124 * math.sin(angle), .124 * math.cos(angle)
        flat_cylinder("Foxhound wheel nut", (face + side * .010, y, z),
                      (face + side * .023, y, z), .012, mats["metal"], pivot, 6)
    flat_cylinder("Foxhound closed hub", (face + side * .006, 0, 0),
                  (face + side * .033, 0, 0), .095, mats["panel"], pivot, 40)
    return pivot


def fender(side, axle_y, mats, root):
    """The photographed angular mudguard silhouette clears the complete wheel."""
    profile = [(axle_y - .69, .85), (axle_y - .49, 1.19),
               (axle_y + .49, 1.19), (axle_y + .69, .85)]
    vertices = []
    for x in (side * .78, side * 1.05):
        vertices += [(x, y, z) for y, z in profile]
        vertices += [(x, y, z - .042) for y, z in profile]
    faces = []
    for i in range(3):
        faces += [(i, i + 1, 9 + i, 8 + i), (4 + i, 12 + i, 13 + i, 5 + i),
                  (i, 4 + i, 5 + i, i + 1), (8 + i, 9 + i, 13 + i, 12 + i)]
    faces += [(0, 8, 12, 4), (3, 7, 15, 11)]
    closed_mesh("Foxhound angular mudguard", vertices, faces, mats["panel"], root, bevel=.006)
    tube("Mudguard dark outer edge", [(side * 1.046, y, z - .025) for y, z in profile],
         .004, mats["rubber"], root)
    box("Foxhound rear mudflap", (side * .9, axle_y + .67, .58), (.30, .018, .48),
        mats["rubber"], bevel=.004, parent=root)


def round_lamp(name, centre, normal, mats, root):
    """Opaque original lamp cover, with the cap facing out from its body cheek."""
    centre, normal = Vector(centre), Vector(normal).normalized()
    flat_cylinder(name + " dark bezel", tuple(centre - normal * .006),
                  tuple(centre + normal * .018), .088, mats["dark"], root, 40)
    flat_cylinder(name + " reflector", tuple(centre + normal * .016),
                  tuple(centre + normal * .024), .064, mats["metal"], root, 40)
    flat_cylinder(name + " opaque lens", tuple(centre + normal * .023),
                  tuple(centre + normal * .027), .053, mats["glass"], root, 40)

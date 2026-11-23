"""Original, non-functional exterior details for the Patria 6x6 study."""

import math

import bpy
from mathutils import Vector

from apache_primitives import box, cylinder, mesh, tube


def panel(name, points, thickness, mat, root, normal):
    """Give a photographed surface outline a shallow, closed thickness."""
    direction = Vector(normal).normalized() * thickness
    vertices = [tuple(Vector(p) - direction) for p in points] + list(points)
    count = len(points)
    faces = [tuple(reversed(range(count))), tuple(range(count, 2 * count))]
    faces += [(i, (i + 1) % count, (i + 1) % count + count, i + count)
              for i in range(count)]
    return mesh(name, vertices, faces, mat, bevel=.003, parent=root)


def wheel(name, centre, side, mats, root):
    """Independent local-X wheel, with an original generic off-road tread."""
    pivot = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent = root
    pivot.location = centre
    profile = [(-.17, .34), (-.197, .38), (-.204, .46), (-.194, .54),
               (-.17, .596), (-.13, .624), (0, .627), (.13, .624),
               (.17, .596), (.194, .54), (.204, .46), (.197, .38),
               (.17, .34)]
    segments = 64
    vertices = [(x, r * math.sin(i * math.tau / segments),
                 r * math.cos(i * math.tau / segments))
                for x, r in profile for i in range(segments)]
    faces = []
    for row in range(len(profile)):
        nxt = (row + 1) % len(profile)
        faces += [(row * segments + i, row * segments + (i + 1) % segments,
                   nxt * segments + (i + 1) % segments, nxt * segments + i)
                  for i in range(segments)]
    mesh(name + ' tyre', vertices, faces, mats['rubber'], smooth=True, parent=pivot)

    # All tread blocks share one mesh, avoiding hundreds of scene objects.
    vertices, faces = [], []
    for row in range(36):
        angle = row * math.tau / 36
        for half in (-1, 1):
            start = len(vertices)
            for radius in (.622, .642):
                for x, tangent in [(half * .015, -.038), (half * .17, -.008),
                                   (half * .17, .056), (half * .015, .026)]:
                    a = angle + tangent / radius
                    vertices.append((x, radius * math.sin(a), radius * math.cos(a)))
            faces += [tuple(start + i for i in f) for f in
                      [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
                       (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]]
    mesh(name + ' tread', vertices, faces, mats['rubber'], bevel=.003, parent=pivot)

    cylinder(name + ' rim', (side * .17, 0, 0), (side * .205, 0, 0), .348,
             mats['dark'], vertices=48, parent=pivot)
    cylinder(name + ' recessed dish', (side * .203, 0, 0), (side * .214, 0, 0),
             .277, mats['seam'], vertices=40, parent=pivot)
    cylinder(name + ' hub', (side * .211, 0, 0), (side * .258, 0, 0), .126,
             mats['dark'], vertices=24, parent=pivot)
    for index in range(10):
        a = index * math.tau / 10
        y, z = .185 * math.sin(a), .185 * math.cos(a)
        cylinder(name + ' lug', (side * .215, y, z), (side * .23, y, z),
                 .018, mats['metal'], vertices=6, parent=pivot)
    for index in range(12):
        a = index * math.tau / 12
        y, z = .306 * math.sin(a), .306 * math.cos(a)
        cylinder(name + ' rim fastener', (side * .207, y, z), (side * .214, y, z),
                 .009, mats['dark'], vertices=8, parent=pivot)
    return pivot


def wheel_arch(side, y, mats, root):
    """Recessed dark wheel-well edge, not a projecting car-style mudguard."""
    vertices = []
    for x in (side * 1.28, side * 1.41):
        for radius in (.684, .710):
            vertices += [(x, y + radius * math.cos(a), .645 + radius * math.sin(a))
                         for a in [i * math.pi / 24 for i in range(25)]]
    faces = []
    for i in range(24):
        faces += [(i, i + 1, 26 + i, 25 + i),
                  (50 + i, 75 + i, 76 + i, 51 + i),
                  (i, 50 + i, 51 + i, i + 1),
                  (25 + i, 26 + i, 76 + i, 75 + i)]
    faces += [(0, 25, 75, 50), (24, 74, 99, 49)]
    mesh('Recessed wheel arch', vertices, faces, mats['seam'], bevel=.006, parent=root)


def handle(name, a, b, stand, mats, root):
    start, end, offset = Vector(a), Vector(b), Vector(stand)
    tube(name, [tuple(start), tuple(start + offset), tuple(end + offset), tuple(end)],
         .014, mats['panel'], parent=root)


def lamp(name, centre, mats, root, rear=False):
    x, y, z = centre
    direction = 1 if rear else -1
    box(name + ' housing', centre, (.22, .12, .29), mats['dark'], .035, root)
    if rear:
        box(name + ' red lens', (x, y + direction * .065, z + .045),
            (.16, .012, .09), mats['marking_red'], .015, root)
        box(name + ' lower lens', (x, y + direction * .065, z - .07),
            (.16, .012, .055), mats['warning'], .012, root)
    else:
        cylinder(name + ' glass', (x, y - .058, z + .03), (x, y - .07, z + .03),
                 .086, mats['glass'], vertices=28, parent=root)
        for dx in (-.033, .033):
            box(name + ' LED reflector', (x + dx, y - .078, z + .029),
                (.047, .009, .042), mats['foam'], .01, root)
        box(name + ' running light', (x, y - .071, z - .09),
            (.13, .014, .035), mats['foam'], .005, root)
    tube(name + ' guard', [(x - .13, y, z + .17), (x - .13, y + direction * .10, z + .17),
                          (x + .13, y + direction * .10, z + .17), (x + .13, y, z + .17)],
         .016, mats['panel'], parent=root)

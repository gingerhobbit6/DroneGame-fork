"""Exterior shapes for the photographic Land Ceptor vehicle study.

These are artist-defined surfaces, not vehicle or launcher engineering data.
"""

import math

import bpy

from apache_primitives import box, cylinder, mesh, tube


def side_solid(name, outline, x, thickness, material, root, bevel=.015):
    """Extrude a Y/Z silhouette across X, useful for the cab and mudguards."""
    area = sum(a[0] * b[1] - b[0] * a[1]
               for a, b in zip(outline, outline[1:] + outline[:1]))
    if area < 0:
        outline = list(reversed(outline))
    count = len(outline)
    vertices = [(x + offset, y, z) for offset in (-thickness / 2, thickness / 2)
                for y, z in outline]
    faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
    faces += [(i, (i + 1) % count, (i + 1) % count + count, i + count)
              for i in range(count)]
    return mesh(name, vertices, faces, material, bevel=bevel, parent=root)


def surface(name, outline, material, root):
    """A thin closed cosmetic face; no transparent interior is implied."""
    obj = mesh(name, outline, [tuple(range(len(outline)))], material, parent=root)
    solid = obj.modifiers.new("Closed exterior skin", "SOLIDIFY")
    solid.thickness = .003
    return obj


def wheel_surface():
    """Closed rounded tyre skin with a restrained, geometric tread silhouette."""
    profile = [(-.215, .325), (-.225, .445), (-.205, .550),
               (-.155, .595), (-.085, .607), (.085, .607),
               (.155, .595), (.205, .550), (.225, .445), (.215, .325)]
    steps = 64
    vertices = [(x, radius * math.sin(i * math.tau / steps),
                 radius * math.cos(i * math.tau / steps))
                for x, radius in profile for i in range(steps)]
    faces = []
    # The final strip closes the inner wall behind the opaque rim.
    for row in range(len(profile)):
        next_row = (row + 1) % len(profile)
        faces += [(row * steps + i, row * steps + (i + 1) % steps,
                   next_row * steps + (i + 1) % steps, next_row * steps + i)
                  for i in range(steps)]
    return vertices, [tuple(reversed(face)) for face in faces]


def tread_surface():
    """Forty-eight staggered tread groups, batched into one local-X mesh."""
    vertices, faces = [], []
    cube_faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
                  (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    for index in range(48):
        for row in (-1, 0, 1):
            angle = (index + (.28 if row else 0)) * math.tau / 48
            tangent, radial = (math.cos(angle), -math.sin(angle)), (math.sin(angle), math.cos(angle))
            start = len(vertices)
            for height in (.600, .625):
                for lateral, along in ((-.048, -.025), (.048, -.025), (.048, .025), (-.048, .025)):
                    # Offset the ends slightly for a chevron-like visual pattern.
                    along += lateral * row * .34
                    vertices.append((row * .117 + lateral,
                                     height * radial[0] + along * tangent[0],
                                     height * radial[1] + along * tangent[1]))
            faces += [tuple(start + i for i in face) for face in cube_faces]
    return vertices, faces


def road_wheel(name, side, y, mats, root):
    """An independently parented wheel: Blender X remains glTF X."""
    tread_vertices, tread_faces = tread_surface()
    height = -min(point[2] for point in tread_vertices)
    pivot = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent = root
    pivot.location = (side * 1.105, y, height)
    pivot["axis"] = "x"
    vertices, faces = wheel_surface()
    mesh(name + " rounded tyre", vertices, faces, mats["rubber"], smooth=True, parent=pivot)
    mesh(name + " individual tread blocks", tread_vertices, tread_faces, mats["rubber"], parent=pivot)
    cylinder(name + " closed steel rim", (-.221, 0, 0), (.221, 0, 0), .338,
             mats["panel"], vertices=48, parent=pivot)
    for sign in (-1, 1):
        cylinder(name + " rim bead", (sign * .218, 0, 0), (sign * .235, 0, 0),
                 .322, mats["paint"], vertices=48, parent=pivot)
        cylinder(name + " shallow hub dish", (sign * .236, 0, 0), (sign * .251, 0, 0),
                 .255, mats["dark"], vertices=40, radius2=.214, parent=pivot)
        cylinder(name + " central hub cover", (sign * .251, 0, 0), (sign * .286, 0, 0),
                 .136, mats["panel"], vertices=32, parent=pivot)
        for i in range(10):
            angle = math.tau * i / 10
            yy, zz = .191 * math.sin(angle), .191 * math.cos(angle)
            cylinder(name + " wheel nut", (sign * .249, yy, zz), (sign * .265, yy, zz),
                     .018, mats["metal"], vertices=6, parent=pivot)
    return pivot


def ladder(name, x, y, low, high, material, root):
    for offset in (-.22, .22):
        tube(name + " rail", [(x, y + offset, low), (x, y + offset, high)],
             .021, material, parent=root)
    count = max(2, round((high - low) / .27))
    for index in range(count + 1):
        z = low + (high - low) * index / count
        cylinder(name + " rung", (x, y - .22, z), (x, y + .22, z),
                 .019, material, vertices=12, parent=root)


def cabinet(name, location, size, mats, root, side=1, louvres=False):
    box(name, location, size, mats["paint"], bevel=.025, parent=root)
    x, y, z = location
    face_x = x + side * (size[0] / 2 + .004)
    box(name + " inset door", (face_x, y, z), (.009, size[1] * .86, size[2] * .82),
        mats["panel"], bevel=.012, parent=root)
    box(name + " handle", (face_x + side * .012, y + size[1] * .27, z),
        (.023, .12, .035), mats["dark"], bevel=.007, parent=root)
    if louvres:
        for index in range(12):
            yy = y - size[1] * .36 + index * size[1] * .065
            box(name + " external vent", (face_x + side * .008, yy, z + size[2] * .1),
                (.009, .023, size[2] * .49), mats["dark"], bevel=.004, parent=root)

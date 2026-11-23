"""Closed cosmetic surface parts for the two photographed C-UAS pallets."""

import math

from mathutils import Vector

from apache_primitives import box, cylinder, mesh


def flat_caps(obj):
    """Keep round side walls smooth without rounding the flat end shading."""
    for polygon in obj.data.polygons:
        if len(polygon.vertices) > 4:
            polygon.use_smooth = False
    return obj


def drum(name, a, b, radius, mat, root, vertices=32, radius2=None):
    return flat_caps(cylinder(name, a, b, radius, mat, vertices,
                              radius2=radius2, parent=root))


def _outward_faces(verts, faces):
    volume = 0.0
    for face in faces:
        a = verts[face[0]]
        for j in range(1, len(face) - 1):
            b, c = verts[face[j]], verts[face[j + 1]]
            volume += (a[0] * (b[1] * c[2] - b[2] * c[1])
                       + a[1] * (b[2] * c[0] - b[0] * c[2])
                       + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6
    return [tuple(reversed(face)) for face in faces] if volume < 0 else faces


def closed_loft(name, rings, mat, root, bevel=0.008):
    """Equal-length closed outlines, with source normals correct before export."""
    count = len(rings[0])
    verts = [point for ring in rings for point in ring]
    faces = [tuple(reversed(range(count)))]
    for row in range(len(rings) - 1):
        for i in range(count):
            j = (i + 1) % count
            faces.append((row * count + i, row * count + j,
                          (row + 1) * count + j, (row + 1) * count + i))
    faces.append(tuple(range(len(verts) - count, len(verts))))
    return mesh(name, verts, _outward_faces(verts, faces), mat,
                bevel=bevel, parent=root)


def side_shell(name, outline, left, right, mat, root, bevel=0.01):
    rings = [[(x, y, z) for y, z in outline] for x in (left, right)]
    return closed_loft(name, rings, mat, root, bevel)


def beam(name, a, b, width, depth, mat, root):
    delta = Vector(b) - Vector(a)
    obj = box(name, (Vector(a) + Vector(b)) / 2,
              (width, depth, delta.length), mat, bevel=0.006, parent=root)
    obj.rotation_euler = delta.to_track_quat("Z", "Y").to_euler()
    return obj


def seam_panel(name, loc, size, mats, root, rotation=(0, 0, 0)):
    back = box(name + " gasket", loc, size, mats["seam"], 0.005, root)
    back.rotation_euler = rotation
    front = box(name + " closed cover", (loc[0], loc[1] - 0.009, loc[2]),
                (size[0] - 0.025, size[1] + 0.004, size[2] - 0.025),
                mats["panel"], 0.006, root)
    front.rotation_euler = rotation
    return front


def bolt(name, loc, normal, mats, root, radius=0.012):
    end = tuple(loc[i] + normal[i] * 0.009 for i in range(3))
    return drum(name, loc, end, radius, mats["metal"], root, 6)


def front_panel(name, x, y, z, width, height, mats, root):
    seam_panel(name, (x, y, z), (width, 0.022, height), mats, root)
    for dx in (-width / 2 + 0.045, width / 2 - 0.045):
        for dz in (-height / 2 + 0.045, height / 2 - 0.045):
            bolt(name + " fastener", (x + dx, y - 0.027, z + dz),
                 (0, -1, 0), mats, root)


def front_handle(name, x, y, z, width, mats, root):
    for dx in (-width / 2, width / 2):
        drum(name + " seat", (x + dx, y + 0.012, z),
             (x + dx, y - 0.035, z), 0.018, mats["panel"], root, 12)
    drum(name + " grip", (x - width / 2, y - 0.035, z),
         (x + width / 2, y - 0.035, z), 0.012, mats["dark"], root, 12)


def optical_window(name, x, y, z, radius, mats, root):
    drum(name + " rim", (x, y + 0.015, z), (x, y - 0.008, z),
         radius, mats["dark"], root)
    drum(name + " flat glass", (x, y - 0.008, z), (x, y - 0.013, z),
         radius * 0.79, mats["glass"], root)


def angled_cover(name, origin, stations, angle, mat, root):
    """A closed external shroud. Stations are distance, half-width/height."""
    sine, cosine = math.sin(angle), math.cos(angle)
    rings = []
    for distance, width, height in stations:
        y, z = origin[1] - distance * cosine, origin[2] + distance * sine
        rings.append([(origin[0] + x, y + h * sine, z + h * cosine)
                      for x, h in ((-width, -height), (width, -height),
                                   (width, height), (-width, height))])
    return closed_loft(name, rings, mat, root)


def fore_point(origin, distance, angle):
    return (origin[0], origin[1] - distance * math.cos(angle),
            origin[2] + distance * math.sin(angle))

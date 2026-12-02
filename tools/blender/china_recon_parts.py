"""Small visual modelling operations for the three Chinese reconnaissance studies.

These are artist-controlled exterior surfaces, not aerodynamic or mechanical
definitions. Coordinates are metres, nose -Y and up Z.
"""

import math

import bpy
from mathutils import Vector

from apache_primitives import cylinder, mesh


def shell(name, sections, material, parent, underside=None, segments=40, lower_chamfer=False):
    """Closed smooth exterior through elliptical cross-sections."""
    vertices = []
    for y, width, z, height in sections:
        for i in range(segments):
            angle = math.tau * i / segments
            vertical = math.sin(angle)
            if lower_chamfer and vertical < 0:
                blend = max(0, min(1, (width - .45) / .25))
                chamfer = -min(1, (1 - abs(math.cos(angle))) / .45)
                vertical = vertical * (1 - blend) + chamfer * blend
            vertices.append((width * math.cos(angle), y, z + height * vertical))
    faces = [tuple(reversed(range(segments)))]
    for row in range(len(sections) - 1):
        faces.extend((row * segments + i, row * segments + (i + 1) % segments,
                      (row + 1) * segments + (i + 1) % segments,
                      (row + 1) * segments + i) for i in range(segments))
    faces.append(tuple((len(sections) - 1) * segments + i for i in range(segments)))
    obj = mesh(name, vertices, faces, material, smooth=True, parent=parent)
    if underside:
        obj.data.materials.append(underside)
        for polygon in obj.data.polygons:
            if 0 < polygon.index < len(faces) - 1 and (polygon.index - 1) % segments >= segments // 2:
                polygon.material_index = 1
    sub = obj.modifiers.new('Soft formed exterior', 'SUBSURF')
    sub.levels = 1
    return obj


def wing(name, stations, material, parent, underside=None):
    """Thin rounded wing skin with artist-defined planform stations."""
    vertices, steps = [], 16
    for x, leading, chord, z, thickness in stations:
        for half, samples in ((1, range(steps + 1)), (-1, range(steps - 1, 0, -1))):
            for i in samples:
                t = (1 - math.cos(math.pi * i / steps)) / 2
                h = thickness * math.sin(math.pi * t) ** .65
                vertices.append((x, leading + chord * t, z + h * (.65 if half > 0 else -.35)))
    count = 2 * steps
    faces = [tuple(reversed(range(count)))]
    for row in range(len(stations) - 1):
        faces.extend((row * count + i, row * count + (i + 1) % count,
                      (row + 1) * count + (i + 1) % count,
                      (row + 1) * count + i) for i in range(count))
    faces.append(tuple((len(stations) - 1) * count + i for i in range(count)))
    obj = mesh(name, vertices, faces, material, smooth=True, parent=parent)
    if underside:
        obj.data.materials.append(underside)
        for polygon in obj.data.polygons:
            if 0 < polygon.index < len(faces) - 1 and (polygon.index - 1) % count >= steps:
                polygon.material_index = 1
    return obj


def panel(name, outline, normal, thickness, material, parent, bevel=.004):
    direction = Vector(normal).normalized() * thickness / 2
    vertices = [tuple(Vector(point) + sign * direction)
                for sign in (-1, 1) for point in outline]
    n = len(outline)
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces.extend((i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n))
    return mesh(name, vertices, faces, material, bevel=bevel, parent=parent)


def propeller(name, location, radius, material, root, blades=2, axis='Y', phase=.2):
    """Independent display pivot, with no real motor or blade specification."""
    pivot = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent = root
    pivot.location = location
    pivot['axis'] = 'y' if axis == 'Z' else 'z'
    hub_a = (0, 0, -radius * .035) if axis == 'Z' else (0, -radius * .035, 0)
    hub_b = (0, 0, radius * .035) if axis == 'Z' else (0, radius * .035, 0)
    cylinder(name + ' hub', hub_a, hub_b, radius * .075, material, vertices=24, parent=pivot)
    contour = [(.07, -.035), (.24, -.07), (.65, -.075), (.94, -.025),
               (1, .015), (.96, .047), (.65, .065), (.22, .035)]
    for blade in range(blades):
        a = phase + math.tau * blade / blades
        vertices = []
        for normal in (-.004, .004):
            for r, t in contour:
                x = radius * (r * math.cos(a) - t * math.sin(a))
                v = radius * (r * math.sin(a) + t * math.cos(a))
                vertices.append((x, v, radius * normal) if axis == 'Z'
                                else (x, radius * normal, v))
        n = len(contour)
        faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        faces.extend((i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n))
        mesh(name + ' swept blade', vertices, faces, material,
             bevel=radius * .003, smooth=True, parent=pivot)
    return pivot

"""Compact inspection stands and optical hardware, original exterior geometry."""

import math

import bpy

from apache_primitives import box, cylinder, mesh, tube


def empty(name, parent, location=(0, 0, 0)):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = location
    return obj


def rig(materials, root, height=1.2):
    """Keep the inspection stand separate from the actual mountable equipment."""
    support = empty("equipment_mount", root)
    head = empty("equipment_head", root, (0, 0, height))
    cylinder("Inspection mast", (0, 0, .12), (0, 0, height), .025,
             materials["metal"], parent=support)
    cylinder("Mast clamp", (0, 0, .68), (0, 0, .73), .035,
             materials["dark"], parent=support)
    box("Clamp lever", (.05, 0, .7), (.08, .02, .02), materials["dark"], .004, support)
    for index in range(3):
        angle = math.tau * index / 3 + math.pi / 2
        x, y = .5 * math.cos(angle), .5 * math.sin(angle)
        cylinder(f"Tripod leg {index}", (0, 0, .87), (x, y, .04), .022,
                 materials["dark"], parent=support)
        cylinder(f"Tripod brace {index}", (0, 0, .27), (x * .62, y * .62, .36), .009,
                 materials["metal"], vertices=10, parent=support)
        box(f"Rubber foot {index}", (x, y, .025), (.065, .065, .05),
            materials["rubber"], .009, support)
    tube("External mast cable", [(0, .04, height), (.04, .06, .7), (.02, .07, .2),
                                (.28, .2, .12)], .005, materials["rubber"], support)
    return head


def bolt(name, x, y, z, material, parent, radius=.004):
    return cylinder(name, (x, y, z), (x, y - .003, z), radius,
                    material, vertices=6, parent=parent)


def aperture(name, x, y, z, radius, materials, parent, depth=.03):
    cylinder(f"{name} gasket", (x, y + depth, z), (x, y, z), radius,
             materials["rubber"], vertices=40, parent=parent)
    cylinder(f"{name} retaining ring", (x, y, z), (x, y - .006, z), radius * .9,
             materials["metal"], vertices=40, parent=parent)
    cylinder(f"{name} coated glass", (x, y - .007, z), (x, y - .009, z), radius * .79,
             materials["lens"], vertices=40, parent=parent)
    for index in range(6):
        angle = math.tau * index / 6
        bolt(f"{name} rim screw {index}", x + radius * .94 * math.cos(angle), y - .007,
             z + radius * .94 * math.sin(angle), materials["dark"], parent, radius * .025)


def sunshade(name, x, y, z, width, length, height, material, parent):
    # A folded upper hood leaves the optical aperture open.
    roof = box(f"{name} roof", (x, y, z + height / 2), (width, length, .008),
               material, .004, parent)
    for side in (-1, 1):
        box(f"{name} edge {side}", (x + side * width / 2, y, z + height * .32),
            (.008, length, height * .36), material, .003, parent)
    return roof


def faceplate(name, outline, y, thickness, material, parent):
    """Extruded X/Z polygon, outward optical face towards Blender -Y."""
    n = len(outline)
    vertices = [(x, y, z) for x, z in outline] + [(x, y + thickness, z) for x, z in outline]
    faces = [tuple(range(n)), tuple(reversed(range(n, n * 2)))]
    faces.extend((i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n))
    return mesh(name, vertices, faces, material, bevel=.003, parent=parent)

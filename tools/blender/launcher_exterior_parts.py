"""Closed cosmetic exterior pieces for the two photographed launcher studies.

These shapes do not represent internal mechanisms or construction drawings.
"""

import math

import bpy
from mathutils import Vector

from apache_primitives import box, cylinder as primitive_cylinder


def cylinder(*args, **kwargs):
    """Smooth round sides, with flat opaque end faces."""
    obj = primitive_cylinder(*args, **kwargs)
    for face in obj.data.polygons:
        if len(face.vertices) > 4:
            face.use_smooth = False
    return obj


def beam(name, start, end, width, depth, material, parent):
    a, b = Vector(start), Vector(end)
    obj = box(name, (a + b) / 2, (width, depth, (b - a).length),
              material, bevel=min(width, depth) * .08, parent=parent)
    obj.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return obj


def static_group(name, position, tilt, root):
    """An authoring transform only, deliberately excluded from motion metadata."""
    group = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(group)
    group.parent = root
    group.location = position
    group.rotation_euler.x = -math.radians(tilt)
    return group


def sealed_cell(name, x, z, length, width, height, mats, parent):
    """A solid rectangular display casing with plain, opaque caps at both ends."""
    box(name + " closed shell", (x, 0, z), (width, length, height),
        mats["paint"], bevel=.012, parent=parent)
    for end in (-1, 1):
        y = end * length / 2
        box(name + " cap surround", (x, y + end*.010, z),
            (width+.016, .030, height+.016), mats["dark"], bevel=.011, parent=parent)
        box(name + " sealed cap face", (x, y + end*.028, z),
            (width-.018, .014, height-.018), mats["panel"], bevel=.006, parent=parent)
        for xx in (-1, 1):
            for zz in (-1, 1):
                position = (x+xx*(width/2-.045), y+end*.036, z+zz*(height/2-.045))
                finish = (position[0], position[1]+end*.004, position[2])
                cylinder(name + " shallow cap fastener", position, finish,
                         .008, mats["metal"], vertices=8, parent=parent)
    for side in (-1, 1):
        for edge in (-1, 1):
            box(name + " exterior edge strip", (x+side*(width/2-.009), 0,
                z+edge*(height/2+.006)), (.023, length-.06, .018),
                mats["panel"], bevel=.003, parent=parent)
    for y in (-length*.34, length*.34):
        box(name + " shallow external band", (x, y, z),
            (width+.026, .038, height+.026), mats["paint"], bevel=.009, parent=parent)


def closed_grille(name, x, y, z, width, height, mats, root, facing=-1):
    """Opaque backing and superficial slats, with no view into equipment."""
    box(name + " dark backing", (x, y, z), (width, .018, height),
        mats["dark"], bevel=.006, parent=root)
    count = max(5, round(width / .055))
    for index in range(count):
        xx = x - width*.46 + width*.92*index/(count-1)
        box(name + " exterior slat", (xx, y+facing*.014, z),
            (.016, .014, height*.88), mats["panel"], bevel=.002, parent=root)

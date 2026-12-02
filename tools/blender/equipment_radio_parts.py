"""Exterior-only radio equipment helpers, authored in metres with -Y forward."""

import math

import bpy

from apache_primitives import box, cylinder, mesh, tube


def group(name, parent, location=(0, 0, 0)):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent, obj.location = parent, location
    return obj


def stand(m, root, height=1.2, radius=.42):
    """A representative inspection stand, separate from the product housing."""
    support = group("equipment_mount", root)
    cylinder("Lower telescopic mast", (0, 0, .16), (0, 0, .82), .033, m["dark"], parent=support)
    cylinder("Upper telescopic mast", (0, 0, .75), (0, 0, height), .024, m["metal"], parent=support)
    for z in (.25, .75, .81, height - .025):
        cylinder("Clamping collar", (0, 0, z), (0, 0, z + .025), .041, m["dark"], parent=support)
    for i in range(3):
        angle = math.tau * i / 3 + math.pi / 6
        foot = (radius * math.cos(angle), radius * math.sin(angle), .028)
        cylinder("Tripod leg", (foot[0] * .1, foot[1] * .1, .78), foot, .018, m["dark"], parent=support)
        cylinder("Tripod brace", (0, 0, .31), (foot[0] * .6, foot[1] * .6, .33), .009, m["metal"], parent=support)
        box("Rubber foot", foot, (.078, .065, .045), m["rubber"], .01, parent=support)
    box("Mast clamp handle", (.06, 0, .79), (.06, .022, .018), m["dark"], .006, parent=support)
    head = group("equipment_head", root, (0, 0, height))
    cylinder("Equipment mounting collar", (0, 0, 0), (0, 0, .025), .045, m["metal"], parent=head)
    return head, support


def lathe(name, profile, mat, parent, segments=64, split_caps=False):
    """Closed rotational housing from external (height, radius) stations."""
    vertices = [(radius * math.cos(math.tau * i / segments),
                 radius * math.sin(math.tau * i / segments), z)
                for z, radius in profile for i in range(segments)]
    faces = []
    for row in range(len(profile) - 1):
        for i in range(segments):
            j = (i + 1) % segments
            faces.append((row * segments + i, row * segments + j,
                          (row + 1) * segments + j, (row + 1) * segments + i))
    if split_caps:
        # Separate cap vertices prevent a flat closing face from darkening the wall.
        bottom, top = len(vertices), len(vertices) + segments
        vertices += vertices[:segments] + vertices[-segments:]
        faces += [tuple(bottom + i for i in reversed(range(segments))),
                  tuple(top + i for i in range(segments))]
    else:
        faces += [tuple(reversed(range(segments))),
                  tuple((len(profile) - 1) * segments + i for i in range(segments))]
    obj = mesh(name, vertices, faces, mat, smooth=True, parent=parent)
    if split_caps:
        obj.data.polygons[-1].use_smooth = False
        obj.data.polygons[-2].use_smooth = False
    return obj


def bolts(parent, m, width, height, y, centre_z, radius=.004):
    for x in (-width / 2, width / 2):
        for z in (centre_z - height / 2, centre_z + height / 2):
            cylinder("Captive cover screw", (x, y, z), (x, y - radius * .7, z), radius,
                     m["metal"], vertices=8, parent=parent)


def flange_bolts(parent, m, radius, z, count=12):
    for i in range(count):
        angle = math.tau * i / count
        x, y = radius * math.cos(angle), radius * math.sin(angle)
        cylinder("Radome flange fastener", (x, y, z), (x, y, z + .008), .007,
                 m["metal"], vertices=6, parent=parent)


def handle(parent, m, x, y, z, height=.14):
    tube("Recessed carry handle", [(x, y, z), (x, y + .035, z + .025),
                                  (x, y + .035, z + height - .025),
                                  (x, y, z + height)], .012, m["rubber"], parent=parent)


def local_material(name, rgb, roughness=.55, metallic=0):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    material.diffuse_color = (*rgb, 1)
    bsdf = material.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return material

"""Closed, static exterior silhouettes for representative Hilux game mounts.

These are original visual props, with solid muzzle caps and decorative marks.
There are no internal parts, working feed paths or operational mechanisms.
"""

import math

import bpy

from apache_primitives import box, cylinder, mesh, tube


def group(name, root, location=(0, 0, 0), rotation=(0, 0, 0)):
    result = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(result)
    result.parent = root
    result.location = location
    result.rotation_euler = rotation
    return result


def side_panel(name, x, outline, thickness, mat, root):
    """Closed plate with an outline in the Y/Z plane."""
    count = len(outline)
    vertices = [(px, y, z) for px in (x - thickness / 2, x + thickness / 2)
                for y, z in outline]
    faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
    faces += [(i, (i + 1) % count, (i + 1) % count + count, i + count)
              for i in range(count)]
    return mesh(name, vertices, faces, mat, bevel=.004, parent=root)


def optic(name, x, y, z, radius, mats, root):
    cylinder(name + " outer rim", (x, y, z), (x, y - .012, z),
             radius, mats["dark"], vertices=32, parent=root)
    cylinder(name + " opaque glass", (x, y - .012, z), (x, y - .016, z),
             radius * .77, mats["lens"], vertices=32, parent=root)
    cylinder(name + " inner reflection", (x, y - .016, z), (x, y - .017, z),
             radius * .38, mats["glass"], vertices=24, parent=root)


def l7a2(mats, root):
    """L7A2 exterior proportions, approximately 1.23 m overall."""
    dark, panel = mats["dark"], mats["panel"]
    box("L7A2 closed receiver", (0, .075, 0), (.085, .365, .115), dark, .006, root)
    box("L7A2 upper cover", (0, .060, .067), (.096, .32, .024), dark, .006, root)
    cylinder("L7A2 barrel silhouette", (0, -.108, .020), (0, -.745, .020),
             .013, dark, vertices=24, parent=root)
    cylinder("L7A2 solid muzzle silhouette", (0, -.738, .020), (0, -.770, .020),
             .018, dark, vertices=24, radius2=.016, parent=root)
    cylinder("L7A2 lower external tube", (0, -.12, -.041), (0, -.58, -.041),
             .011, dark, vertices=20, parent=root)
    box("L7A2 front external block", (0, -.590, -.012), (.038, .048, .076), dark, .006, root)
    side_panel("L7A2 solid rear stock", 0,
               [(.245, .043), (.31, .028), (.46, .025), (.46, -.090),
                (.36, -.09), (.30, -.049), (.245, -.042)], .065, mats["rubber"], root)
    grip = box("L7A2 closed grip silhouette", (0, .20, -.108),
               (.052, .065, .12), mats["rubber"], .013, root)
    grip.rotation_euler.x = -.17
    tube("L7A2 fixed carry handle", [(.020, -.065, .075), (.025, -.065, .130),
         (.025, .045, .130), (.020, .045, .075)], .007, dark, root)
    cylinder("L7A2 carry handle grip", (.025, -.055, .130), (.025, .035, .130),
             .010, mats["rubber"], vertices=16, parent=root)
    box("L7A2 front sight silhouette", (0, -.666, .061), (.022, .025, .061), dark, .003, root)
    box("L7A2 rear sight silhouette", (0, .185, .092), (.029, .029, .027), dark, .003, root)
    for side in (-1, 1):
        cylinder("L7A2 folded external support", (side * .021, -.54, -.062),
                 (side * .043, -.28, -.066), .008, dark, vertices=12, parent=root)
        for y in (-.045, .075, .185):
            cylinder("L7A2 receiver fastener impression", (side * .043, y, -.010),
                     (side * .045, y, -.010), .0045, panel, vertices=12, parent=root)


def l111a1(mats, root):
    """Photograph-led L111A1/M2 exterior, approximately 1.656 m overall."""
    dark, panel = mats["dark"], mats["panel"]
    box("L111A1 closed rectangular receiver", (0, .150, 0),
        (.16, .52, .16), dark, .007, root)
    box("L111A1 flat upper cover", (0, .145, .092), (.175, .50, .024), dark, .006, root)
    cylinder("L111A1 closed jacket exterior", (0, -.11, .025), (0, -.45, .025),
             .039, dark, vertices=32, parent=root)
    cylinder("L111A1 long heavy barrel silhouette", (0, -.43, .025), (0, -1.081, .025),
             .022, dark, vertices=28, radius2=.018, parent=root)
    cylinder("L111A1 closed muzzle cap", (0, -1.073, .025), (0, -1.081, .025),
             .022, dark, vertices=28, parent=root)
    # Shallow dark marks give the jacket's visible rhythm without open holes.
    for y in (-.17, -.235, -.30, -.365):
        for angle in (0, math.pi / 2, math.pi, math.pi * 1.5):
            x, z = .039 * math.cos(angle), .025 + .039 * math.sin(angle)
            cylinder("L111A1 jacket vent impression", (x, y, z),
                     (x * 1.025, y, .025 + (z - .025) * 1.025), .010,
                     mats["rubber"], vertices=16, parent=root)
    box("L111A1 front sight silhouette", (0, -.66, .072), (.025, .030, .065), dark, .003, root)
    box("L111A1 rear sight silhouette", (0, .280, .127), (.045, .034, .056), dark, .003, root)
    box("L111A1 rear grip bridge", (0, .463, -.005), (.235, .085, .035), dark, .007, root)
    for side in (-1, 1):
        cylinder("L111A1 fixed rear grip", (side * .105, .554, -.075),
                 (side * .105, .554, .080), .021, mats["rubber"], vertices=20, parent=root)
        cylinder("L111A1 grip connector", (side * .105, .42, 0),
                 (side * .105, .55, 0), .012, dark, vertices=16, parent=root)
        for y in (-.035, .10, .24, .365):
            cylinder("L111A1 external fastener impression", (side * .080, y, -.015),
                     (side * .083, y, -.015), .006, panel, vertices=12, parent=root)


def closed_case(name, location, size, mats, root):
    x, y, z = location
    width, length, height = size
    box(name, location, size, mats["dark"], .018, root)
    box(name + " lid", (x, y, z + height / 2),
        (width + .015, length + .015, .025), mats["panel"], .007, root)
    for side in (-1, 1):
        box(name + " latch impression", (x + side * width * .30, y - length / 2 - .004, z + .03),
            (.034, .012, .060), mats["panel"], .004, root)

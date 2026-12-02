"""CH-901 exterior from Wang Sheng's labelled Zhuhai 2018 exhibit photograph.

The 1.2 m length and span are illustration assumptions. Published figures vary.
No launcher or internal systems. Blender metres, nose -Y, up Z.
"""

import math

import bpy

from apache_primitives import box, cylinder, mesh, sphere, tube


def _shell(mats, root):
    sections = [(-.49, .072), (-.42, .076), (-.28, .075),
                (.03, .067), (.28, .055), (.43, .043), (.53, .032)]
    vertices = [(radius * math.cos(i * math.tau / 48), y,
                 .7 + radius * math.sin(i * math.tau / 48))
                for y, radius in sections for i in range(48)]
    faces = [tuple(reversed(range(48)))]
    for row in range(len(sections) - 1):
        faces += [(row * 48 + i, row * 48 + (i + 1) % 48,
                   (row + 1) * 48 + (i + 1) % 48, (row + 1) * 48 + i)
                  for i in range(48)]
    faces.append(tuple((len(sections) - 1) * 48 + i for i in range(48)))
    mesh("CH-901 tapered cylindrical body", vertices, faces, mats["paint"],
         smooth=True, parent=root)
    # A solid visual nose cradle with a shallow recess around the optical housing.
    sphere("Nose dark recess", (0, -.493, .7), (.066, .035, .061), mats["dark"], root)
    sphere("Rounded camera exterior", (0, -.515, .7), (.052, .051, .047),
           mats["panel"], root, segments=40, rings=20)
    for x, radius in ((-.021, .017), (.022, .010)):
        cylinder("Nose optical rim", (x, -.559, .7), (x, -.565, .7),
                 radius + .0025, mats["dark"], vertices=32, parent=root)
        cylinder("Nose optical window", (x, -.566, .7), (x, -.567, .7),
                 radius, mats["lens"], vertices=32, parent=root)
    # The photograph shows a thick upper brow, open beneath, not a full cone.
    vertices = []
    for y, rx, rz in ((-.572, .060, .032), (-.545, .071, .050),
                      (-.515, .073, .052), (-.474, .075, .052)):
        for index in range(25):
            angle = index * math.pi / 24
            vertices.append((rx * math.cos(angle), y, .724 + rz * math.sin(angle)))
    faces = [(row * 25 + i, row * 25 + i + 1,
              (row + 1) * 25 + i + 1, (row + 1) * 25 + i)
             for row in range(3) for i in range(24)]
    hood = mesh("CH-901 upper nose hood", vertices, faces, mats["paint"],
                smooth=True, parent=root)
    solid = hood.modifiers.new("Closed cosmetic shell lip", "SOLIDIFY")
    solid.thickness = .004
    for y, radius in ((-.4, .0764), (.28, .0554), (.49, .0375)):
        points = [(radius * math.cos(i * math.tau / 64), y,
                   .7 + radius * math.sin(i * math.tau / 64)) for i in range(65)]
        tube("Fine shell joint", points, .0005, mats["seam"], parent=root)


def _wing(name, span, leading, chord, z, material, root):
    # Simple rounded visual sections; no functional aerofoil specification.
    vertices = []
    profile = [(0, 0), (.05, .007), (.30, .010), (.75, .004),
               (1, 0), (.75, -.002), (.30, -.004), (.05, -.003)]
    for x in (-span / 2, -.07, .07, span / 2):
        for reach, height in profile:
            vertices.append((x, leading + reach * chord, z + height))
    faces = [tuple(reversed(range(8))), tuple(range(24, 32))]
    faces += [(row * 8 + i, row * 8 + (i + 1) % 8,
               (row + 1) * 8 + (i + 1) % 8, (row + 1) * 8 + i)
              for row in range(3) for i in range(8)]
    mesh(name, vertices, faces, material, smooth=True, parent=root)


def _tail(mats, root):
    _wing("CH-901 forward straight wing", 1.2, -.365, .11, .704, mats["paint"], root)
    _wing("CH-901 lower rear wing", .91, .405, .086, .657, mats["paint"], root)
    for side in (-1, 1):
        outline = [(side * .033, .34, .721), (side * .12, .367, .9),
                   (side * .14, .435, .922), (side * .055, .524, .73)]
        vertices = [(x + offset, y, z) for offset in (-.002, .002) for x, y, z in outline]
        faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
                 (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        mesh("CH-901 canted rear fin", vertices, faces, mats["paint"],
             bevel=.0015, parent=root)
        cylinder("Rear visible fin hinge", (side * .035, .47, .716),
                 (side * .039, .47, .716), .014, mats["panel"], vertices=24, parent=root)
        for x in (.2, .48):
            box("Forward wing hinge detail", (side * x, -.264, .707),
                (.014, .015, .004), mats["panel"], bevel=.001, parent=root)
        tube("Rear wing trailing edge joint", [(side * .065, .475, .661),
                                               (side * .435, .475, .661)],
             .00045, mats["seam"], parent=root)


def _propeller(mats, root):
    cylinder("Rear motor exterior", (0, .51, .7), (0, .565, .7),
             .029, mats["panel"], vertices=32, radius2=.022, parent=root)
    cylinder("Opaque motor-to-hub cover", (0, .562, .7), (0, .576, .7),
             .014, mats["panel"], vertices=24, parent=root)
    rotor = bpy.data.objects.new("propeller", None)
    bpy.context.collection.objects.link(rotor)
    rotor.parent = root
    rotor.location = (0, .574, .7)
    rotor.rotation_euler.y = .28
    for side in (-1, 1):
        outline = [(side * .012, 0), (side * .04, -.008),
                   (side * .135, -.013), (side * .15, -.004),
                   (side * .143, .007), (side * .035, .012)]
        vertices = [(x, y, z) for y in (-.0015, .0015) for x, z in outline]
        count = len(outline)
        faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
        faces += [(i, (i + 1) % count, (i + 1) % count + count, i + count)
                  for i in range(count)]
        mesh("CH-901 rear two-blade propeller", vertices, faces, mats["dark"],
             bevel=.001, parent=rotor)
    cylinder("Propeller hub", (0, -.005, 0), (0, .012, 0), .014,
             mats["panel"], vertices=24, parent=rotor)
    return rotor


def build_ch901(mats, root):
    _shell(mats, root)
    _tail(mats, root)
    moving = {"propeller": _propeller(mats, root)}
    for part in root.children_recursive:
        if part.type == "MESH":
            for face in part.data.polygons:
                if len(face.vertices) > 4:
                    face.use_smooth = False
    return moving

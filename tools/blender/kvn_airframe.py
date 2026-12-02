"""Photograph-led KVN exterior, using the yellow rectangular-frame baseline.

Primary visual evidence is the HUR aircraft card and the Ushkuynyk-credited
photograph reproduced by UNITED24 on 15 October 2025. External proportions are
an artist's estimate: no verified overall dimensions were found. This is a
closed, nonfunctional game shell, without internal equipment or cable routing.
Blender metres, nose -Y and up Z. Each propeller has a local Z pivot.
"""

import math

import bpy

from apache_primitives import box, cylinder, mesh


def _flat(name, outline, z, thickness, material, parent):
    """A thin laminate outline with restrained, scale-appropriate edge rounding."""
    count = len(outline)
    vertices = [(x, y, z - thickness / 2) for x, y in outline]
    vertices += [(x, y, z + thickness / 2) for x, y in outline]
    faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
    faces += [(i, (i + 1) % count, (i + 1) % count + count, i + count)
              for i in range(count)]
    return mesh(name, vertices, faces, material, bevel=.0012, parent=parent)


def _frame(mats, root):
    """The photographed perimeter and wide diagonal webs distinguish this KVN."""
    frame_z = .716
    box("KVN central laminate", (0, 0, frame_z), (.124, .38, .007),
        mats["paint"], bevel=.002, parent=root)
    for side in (-1, 1):
        box("KVN outer side strip", (side * .232, 0, frame_z),
            (.011, .492, .007), mats["paint"], bevel=.0012, parent=root)
        box("KVN outer end strip", (0, side * .242, frame_z),
            (.464, .011, .007), mats["paint"], bevel=.0012, parent=root)
        for end in (-1, 1):
            outline = [(.062, .024), (.083, .070), (.112, .128),
                       (.216, .220), (.244, .226), (.244, .253),
                       (.211, .253), (.188, .216), (.091, .158),
                       (.062, .132)]
            _flat("KVN swept laminate web", [(side * x, end * y) for x, y in outline],
                  frame_z, .007, mats["paint"], root)
    for x in (-.052, .052):
        for y in (-.14, .14):
            cylinder("KVN restrained frame fastener", (x, y, .721), (x, y, .724),
                     .0032, mats["metal"], vertices=10, parent=root)


def _canister(mats, root):
    """Opaque closed capsule, reflecting the external outline only."""
    rings = [(-.397, .006), (-.391, .031), (-.374, .058), (-.351, .076),
             (-.326, .086), (-.288, .09), (.188, .09), (.237, .081),
             (.269, .061), (.282, .026), (.284, .006)]
    count = 40
    vertices = [(radius * math.cos(i * math.tau / count), y,
                 .613 + radius * math.sin(i * math.tau / count))
                for y, radius in rings for i in range(count)]
    faces = [tuple(reversed(range(count)))]
    for row in range(len(rings) - 1):
        faces += [(row * count + i, row * count + (i + 1) % count,
                   (row + 1) * count + (i + 1) % count, (row + 1) * count + i)
                  for i in range(count)]
    faces.append(tuple((len(rings) - 1) * count + i for i in range(count)))
    shell = mesh("KVN closed external canister", vertices, faces, mats["dark"],
                 smooth=True, parent=root)
    modifier = shell.modifiers.new("Rounded external capsule", "SUBSURF")
    modifier.levels = 1
    modifier.render_levels = 1
    # Flat supporting silhouettes visible below the laminate in the photograph.
    for y in (-.216, .182):
        box("KVN canister external collar", (0, y, .617), (.204, .012, .197),
            mats["rubber"], bevel=.004, parent=root)


def _topside(mats, root):
    box("KVN pale upper backing pad", (0, .043, .724), (.177, .178, .006),
        mats["foam"], bevel=.002, parent=root)
    for side in (-1, 1):
        x = side * .044
        box("KVN plain wrapped upper pack", (x, .043, .779), (.08, .164, .113),
            mats["rubber"], bevel=.008, parent=root)
        box("KVN shallow upper pack cap", (x, .043, .838), (.075, .155, .007),
            mats["dark"], bevel=.003, parent=root)
    for y in (-.015, .104):
        box("KVN broad top retaining band", (0, y, .845), (.169, .012, .006),
            mats["dark"], bevel=.001, parent=root)
        for side in (-1, 1):
            box("KVN retaining band side", (side * .086, y, .784),
                (.005, .012, .12), mats["dark"], bevel=.001, parent=root)
    # The visible forward-facing lens establishes front/back, unlike a top photo.
    box("KVN square camera housing", (0, -.169, .758), (.076, .067, .073),
        mats["dark"], bevel=.003, parent=root)
    box("KVN camera face", (0, -.205, .758), (.07, .006, .064),
        mats["rubber"], bevel=.001, parent=root)
    cylinder("KVN camera bezel", (0, -.208, .758), (0, -.216, .758),
             .019, mats["dark"], vertices=32, parent=root)
    cylinder("KVN glass camera face", (0, -.2165, .758), (0, -.218, .758),
             .0145, mats["lens"], vertices=32, parent=root)
    for x in (-.028, .028):
        for z in (.735, .781):
            cylinder("KVN camera corner screw", (x, -.208, z), (x, -.210, z),
                     .0021, mats["metal"], vertices=8, parent=root)


def _blade(name, angle, handedness, mat, rotor):
    """A softly swept visual paddle, not a calculated aerodynamic section."""
    sections = [(.013, .007, -.003), (.031, .014, -.005), (.066, .018, -.010),
                (.100, .017, -.014), (.127, .011, -.019), (.142, .0015, -.022)]
    vertices = []
    for radius, width, sweep in sections:
        for edge in range(8):
            a = edge * math.tau / 8
            lateral = handedness * (sweep + width * math.cos(a))
            z = .003 * math.sin(a) + handedness * lateral * .16
            vertices.append((radius * math.cos(angle) - lateral * math.sin(angle),
                             radius * math.sin(angle) + lateral * math.cos(angle), z))
    faces = [tuple(reversed(range(8)))]
    for row in range(len(sections) - 1):
        faces += [(row * 8 + i, row * 8 + (i + 1) % 8,
                   (row + 1) * 8 + (i + 1) % 8, (row + 1) * 8 + i)
                  for i in range(8)]
    faces.append(tuple((len(sections) - 1) * 8 + i for i in range(8)))
    obj = mesh(name, vertices, faces, mat, smooth=True, parent=rotor)
    modifier = obj.modifiers.new("Paddle surface smoothing", "SUBSURF")
    modifier.levels = 1
    modifier.render_levels = 1


def build_kvn(mats, root):
    _frame(mats, root)
    _canister(mats, root)
    _topside(mats, root)
    moving = {}
    for key, x, y, handedness in [
        ("rotor_fl", -.232, -.242, 1), ("rotor_fr", .232, -.242, -1),
        ("rotor_rl", -.232, .242, -1), ("rotor_rr", .232, .242, 1),
    ]:
        cylinder("KVN motor lower mount", (x, y, .719), (x, y, .727),
                 .025, mats["dark"], vertices=32, parent=root)
        cylinder("KVN closed motor exterior", (x, y, .727), (x, y, .766),
                 .023, mats["dark"], vertices=32, parent=root)
        cylinder("KVN motor crown", (x, y, .766), (x, y, .772),
                 .021, mats["dark"], vertices=32, parent=root)
        rotor = bpy.data.objects.new(key, None)
        bpy.context.collection.objects.link(rotor)
        rotor.parent = root
        rotor.location = (x, y, .779)
        rotor.rotation_euler.z = .2 + (0.35 if x * y > 0 else 0)
        rotor["axis"] = "y"
        for blade in range(3):
            _blade("KVN three-blade propeller", blade * math.tau / 3,
                   handedness, mats["rubber"], rotor)
        cylinder("KVN propeller hub", (0, 0, -.004), (0, 0, .005),
                 .013, mats["rubber"], vertices=24, parent=rotor)
        cylinder("KVN propeller cap", (0, 0, .005), (0, 0, .015),
                 .006, mats["dark"], vertices=12, parent=rotor)
        moving[key] = rotor
    return moving

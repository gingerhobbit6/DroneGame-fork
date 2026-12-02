"""Original adult soldier exterior, authored in the game's metre/Y-up coordinates.

The clothing, armour and radio are illustrative, not a named unit or device.
Rigid segments intentionally match the existing low-cost game pose joints.
"""
import math
import bpy
from mathutils import Vector
from apache_primitives import box, cylinder, mesh, sphere, tube


def point(value):
    x, y, z = value
    return (x, -z, y)


def block(name, position, size, material, parent, bevel=.008):
    return box(name, point(position), (size[0], size[2], size[1]), material, bevel, parent)


def oval(name, position, size, material, parent, segments=16, rings=8):
    return sphere(name, point(position), (size[0], size[2], size[1]), material, parent, segments, rings)


def rod(name, a, b, radius, material, parent, radius2=None, vertices=12):
    return cylinder(name, point(a), point(b), radius, material, vertices, radius2, parent)


def cord(name, points, radius, material, parent):
    return tube(name, [point(p) for p in points], radius, material, parent)


def vertical_loft(name, x, sections, material, parent):
    # (height, half-width, half-depth, fore/aft centre), with an anatomical taper.
    sides = 16
    vertices = [point((x + width * math.cos(i * math.tau / sides), y,
                       centre + depth * math.sin(i * math.tau / sides)))
                for y, width, depth, centre in sections for i in range(sides)]
    faces = [tuple(reversed(range(sides)))]
    for row in range(len(sections) - 1):
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((row * sides + i, row * sides + j,
                          (row + 1) * sides + j, (row + 1) * sides + i))
    faces.append(tuple((len(sections) - 1) * sides + i for i in range(sides)))
    return mesh(name, vertices, faces, material, smooth=True, parent=parent)


def helmet(materials, parent):
    segments, rows = 24, 8
    vertices = []
    for row in range(rows + 1):
        phi = .02 + row / rows * 1.69
        for i in range(segments):
            angle = i * math.tau / segments
            vertices.append(point((.139 * math.sin(phi) * math.cos(angle),
                                   1.64 + .108 * math.cos(phi),
                                   .150 * math.sin(phi) * math.sin(angle))))
    faces = []
    for row in range(rows):
        for i in range(segments):
            j = (i + 1) % segments
            faces.append((row * segments + i, row * segments + j,
                          (row + 1) * segments + j, (row + 1) * segments + i))
    shell = mesh('Fabric helmet shell', vertices, faces, materials['cloth'], smooth=True, parent=parent)
    solid = shell.modifiers.new('Helmet shell thickness', 'SOLIDIFY')
    solid.thickness = .006
    cord('Helmet edge binding', [( .139 * math.cos(i * math.tau / segments), 1.625,
                                   .149 * math.sin(i * math.tau / segments)) for i in range(segments + 1)], .004, materials['webbing'], parent)
    cord('Chin retention strap', [(-.126, 1.64, 0), (-.097, 1.55, .055), (0, 1.51, .075),
                                  (.097, 1.55, .055), (.126, 1.64, 0)], .006, materials['webbing'], parent)
    block('Helmet front bracket', (0, 1.67, .135), (.047, .055, .018), materials['dark'], parent, .003)


def legs(materials, parent, side):
    x = side * .09
    vertical_loft('Tapered trouser leg', x, [(.11, .052, .062, 0), (.23, .060, .067, 0),
                  (.39, .070, .078, 0), (.47, .077, .083, .004), (.56, .078, .080, 0),
                  (.69, .086, .085, -.005), (.82, .089, .090, -.005), (.91, .086, .083, 0)], materials['cloth'], parent)
    block('Boot sole', (x, .027, .047), (.126, .054, .270), materials['rubber'], parent, .012)
    block('Boot toe', (x, .079, .088), (.119, .082, .177), materials['boot'], parent, .025)
    oval('Boot ankle', (x, .14, -.025), (.061, .105, .076), materials['boot'], parent)
    for y in [.115, .139, .163]:
        cord('Boot lace', [(x - .032, y, .05), (x, y + .005, .062), (x + .032, y, .05)], .0025, materials['lace'], parent)
    block('Knee pad', (x, .475, .079), (.108, .138, .033), materials['webbing'], parent, .025)
    block('Cargo pocket', (x + side * .075, .718, .005), (.047, .158, .117), materials['cloth'], parent, .012)
    block('Pocket flap', (x + side * .099, .786, .009), (.010, .037, .121), materials['webbing'], parent, .003)
    for height in [.23, .55, .83]:
        cord('Trouser fold seam', [(x - .048, height, .056), (x, height - .009, .077), (x + .048, height, .056)], .002, materials['fold'], parent)


def torso(materials, parent):
    vertical_loft('Uniform torso', 0, [(.88, .150, .092, 0), (.99, .160, .100, 0),
                  (1.14, .185, .117, 0), (1.30, .213, .126, 0), (1.41, .218, .109, 0),
                  (1.47, .122, .072, 0)], materials['cloth'], parent)
    block('Front armour carrier', (0, 1.22, .117), (.355, .405, .084), materials['webbing'], parent, .035)
    block('Rear armour carrier', (0, 1.23, -.119), (.348, .397, .070), materials['webbing'], parent, .030)
    for side in [-1, 1]:
        block('Side cummerbund', (side * .187, 1.16, 0), (.047, .226, .212), materials['webbing'], parent, .008)
        cord('Shoulder webbing', [(side * .113, 1.24, -.160), (side * .113, 1.42, -.075),
                                 (side * .112, 1.442, .020), (side * .11, 1.32, .161)], .018, materials['webbing'], parent)
    for x in [-.115, 0, .115]:
        block('Magazine pouch', (x, 1.115, .185), (.101, .174, .066), materials['pouch'], parent, .010)
        block('Pouch closure', (x, 1.197, .185), (.101, .026, .073), materials['webbing'], parent, .003)
        block('Pouch webbing tab', (x, 1.11, .221), (.016, .120, .006), materials['webbing'], parent, .002)
    block('Uniform belt', (0, .939, 0), (.319, .041, .217), materials['dark'], parent, .014)
    block('Belt buckle', (0, .94, .113), (.045, .030, .012), materials['metal'], parent, .003)
    for x in [-.13, -.065, 0, .065, .13]:
        for y in [1.30, 1.335]:
            block('Carrier webbing loop', (x, y, .164), (.049, .012, .006), materials['pouch'], parent, .001)
    helmet(materials, parent)


def arms_and_rifle(materials, parent):
    for side in [-1, 1]:
        shoulder = (side * .219, 1.399, 0)
        elbow = (side * .247, 1.103, .074)
        hand = (side * .071, 1.077, .263)
        rod('Upper sleeve', shoulder, elbow, .067, materials['cloth'], parent, .052)
        oval('Shoulder sleeve cap', shoulder, (.070, .075, .071), materials['cloth'], parent)
        rod('Lower sleeve', elbow, hand, .054, materials['cloth'], parent, .042)
        oval('Elbow reinforcement', elbow, (.056, .063, .059), materials['webbing'], parent)
        rod('Cuff', (side * .101, 1.081, .233), hand, .045, materials['webbing'], parent, .043)
    # Generic external rifle silhouette, with no mechanism or operational internals.
    block('Rifle receiver', (.027, 1.096, .311), (.055, .077, .292), materials['dark'], parent, .006)
    block('Rifle stock', (.027, 1.095, .117), (.053, .094, .143), materials['dark'], parent, .010)
    block('Rifle handguard', (.027, 1.104, .487), (.048, .067, .135), materials['metal'], parent, .004)
    rod('Rifle barrel exterior', (.027, 1.108, .55), (.027, 1.095, .722), .010, materials['metal'], parent, vertices=12)
    block('Rifle magazine exterior', (.027, .994, .309), (.037, .152, .067), materials['metal'], parent, .007)
    block('Rifle sight housing', (.027, 1.163, .322), (.040, .040, .067), materials['dark'], parent, .005)
    block('Rifle sight glass', (.027, 1.164, .357), (.025, .023, .003), materials['lens'], parent, .001)
    for z in [.439, .467, .495, .523]:
        for side in [-1, 1]:
            block('Handguard slot', (.027 + side * .025, 1.11, z), (.002, .015, .015), materials['dark'], parent, .001)


def face_and_hands(materials, head, hands):
    rod('Neck', (0, 1.445, 0), (0, 1.535, 0), .045, materials['skin'], head)
    oval('Head', (0, 1.591, .007), (.090, .124, .090), materials['skin'], head, 24, 16)
    oval('Jaw', (0, 1.541, .018), (.075, .058, .071), materials['skin'], head)
    oval('Nose', (0, 1.593, .097), (.018, .030, .023), materials['skin'], head)
    for side in [-1, 1]:
        oval('Ear', (side * .091, 1.591, .001), (.014, .030, .021), materials['skin'], head)
        oval('Eye socket', (side * .034, 1.621, .087), (.024, .010, .005), materials['shade'], head)
        oval('Eye', (side * .034, 1.621, .091), (.015, .005, .003), materials['eye'], head, 12, 6)
        oval('Pupil', (side * .034, 1.621, .094), (.004, .004, .002), materials['dark'], head, 10, 6)
        oval('Hand', (side * .069, 1.075, .266), (.044, .036, .048), materials['skin'], hands)
        for finger in range(3):
            rod('Curled fingers', (side * .065, 1.052 + finger * .010, .283),
                (side * .037, 1.050 + finger * .010, .303), .008, materials['skin'], hands, vertices=8)
    cord('Mouth crease', [(-.022, 1.552, .085), (0, 1.550, .089), (.022, 1.552, .085)], .002, materials['shade'], head)


def manpack(materials, parent):
    block('Removable radio pack', (0, 1.214, -.249), (.282, .368, .163), materials['pack'], parent, .028)
    block('Pack bottom protector', (0, 1.045, -.250), (.291, .042, .172), materials['rubber'], parent, .008)
    block('External radio fascia', (0, 1.29, -.335), (.214, .129, .016), materials['dark'], parent, .007)
    block('Blank radio display', (-.037, 1.303, -.346), (.091, .050, .005), materials['lens'], parent, .003)
    for x in [.035, .075]:
        rod('Radio dial', (x, 1.29, -.344), (x, 1.29, -.355), .014, materials['rubber'], parent)
    for x in [-.100, .100]:
        cord('Pack retaining strap', [(x, 1.37, -.21), (x, 1.39, -.26), (x, 1.34, -.337), (x, 1.07, -.337)], .010, materials['webbing'], parent)
    rod('Antenna connector', (.101, 1.382, -.257), (.101, 1.427, -.257), .014, materials['dark'], parent)
    rod('Flexible antenna', (.101, 1.427, -.257), (.12, 1.918, -.280), .0035, materials['dark'], parent, .0018, 8)
    cord('Radio cable', [(.13, 1.36, -.23), (.18, 1.42, -.12), (.17, 1.47, .01), (.145, 1.36, .14)], .004, materials['dark'], parent)


def build_soldier(materials, root):
    pivots = {'torso': (0, .9, 0), 'leg_l': (-.09, .9, 0), 'leg_r': (.09, .9, 0),
              'arms': (0, 1.4, 0), 'head': (0, .9, 0), 'hands': (0, 1.4, 0), 'manpack': (0, .9, 0)}
    groups = {}
    for name in pivots:
        group = bpy.data.objects.new(f'soldier_{name}_joint', None)
        bpy.context.collection.objects.link(group)
        group.parent = root
        group['segment'] = f'soldier_{name}'
        group['optional'] = name == 'manpack'
        groups[name] = group
    torso(materials, groups['torso'])
    legs(materials, groups['leg_l'], -1); legs(materials, groups['leg_r'], 1)
    arms_and_rifle(materials, groups['arms'])
    face_and_hands(materials, groups['head'], groups['hands'])
    manpack(materials, groups['manpack'])
    bpy.context.view_layer.update()
    for name, group in groups.items():
        children = [(obj, obj.matrix_world.copy()) for obj in group.children]
        group.location = point(pivots[name])
        bpy.context.view_layer.update()
        for obj, matrix in children:
            obj.matrix_world = matrix
        group['pivot_gltf'] = list(pivots[name])
    bpy.context.view_layer.update()
    return groups

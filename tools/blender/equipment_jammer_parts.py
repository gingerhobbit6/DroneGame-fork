"""Shared exterior-only supports and operator poses for jammer artwork, in metres."""

import math

import bpy
from apache_primitives import box, cylinder, mesh, sphere, tube
from soldier_geometry import torso, legs, face_and_hands
from soldier_surface import make_materials as soldier_materials, prepare_surfaces


def group(name, parent, location=(0, 0, 0)):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = location
    return obj


def assembly(root, height=1.5):
    return (group('equipment_head', root, (0, 0, height)),
            group('equipment_mount', root))


def profile(name, outline, width, material, parent, bevel=.008):
    """Closed side silhouette: outline is (forward/back Y, height Z)."""
    count = len(outline)
    vertices = [(x, y, z) for x in [-width / 2, width / 2] for y, z in outline]
    faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
    faces.extend((i, (i + 1) % count, (i + 1) % count + count, i + count) for i in range(count))
    return mesh(name, vertices, faces, material, bevel=bevel, parent=parent)


def screw(name, x, y, z, material, parent, axis='x', radius=.005):
    delta = (radius * .7, 0, 0) if axis == 'x' else (0, radius * .7, 0)
    cylinder(name, (x - delta[0], y - delta[1], z),
             (x + delta[0], y + delta[1], z), radius, material, 8, parent=parent)


def tripod(materials, parent, height=1.5, spread=.65):
    cylinder('Telescopic mast lower', (0, 0, .18), (0, 0, height * .7), .037, materials['metal'], parent=parent)
    cylinder('Telescopic mast upper', (0, 0, height * .6), (0, 0, height), .027, materials['metal'], parent=parent)
    for z in [.32, height * .65, height - .06]:
        cylinder('Mast clamp', (0, 0, z - .025), (0, 0, z + .025), .05, materials['dark'], parent=parent)
        box('Clamp toggle', (.055, 0, z), (.07, .024, .02), materials['metal'], .005, parent)
    for index in range(3):
        angle = index * math.tau / 3 + math.pi / 6
        x, y = spread * math.cos(angle), spread * math.sin(angle)
        cylinder('Tripod telescopic leg', (x, y, .06), (0, 0, height * .66), .024, materials['dark'], parent=parent)
        cylinder('Leg brace', (x * .53, y * .53, height * .32), (0, 0, .26), .009, materials['metal'], 10, parent=parent)
        box('Rubber foot', (x, y, .035), (.12, .13, .05), materials['rubber'], .01, parent)
    # Clear the three deployed legs. The old rear-right position crossed a leg.
    case_x, case_y = (.50, -.30) if spread < .6 else (.65, -.36)
    box('Closed field electronics case', (case_x, case_y, .18), (.40, .30, .30), materials['paint'], .03, parent)
    for x in [case_x - .17, case_x + .17]:
        box('Case protection rail', (x, case_y, .18), (.025, .31, .31), materials['rubber'], .006, parent)
        for y in [case_y - .12, case_y + .12]:
            box('Case rubber foot', (x, y, .015), (.06, .055, .03), materials['rubber'], .006, parent)
    tube('Case carrying handle', [(case_x - .08, case_y, .33), (case_x - .08, case_y, .365),
                                 (case_x + .08, case_y, .365), (case_x + .08, case_y, .33)], .012, materials['dark'], parent)
    tube('External supply cable', [(0, -.045, height - .1), (.06, -.08, .75),
                                  (.15, -.14, .12), (case_x, case_y + .04, .33)], .009, materials['rubber'], parent)


def operator(parent, front_hand=-.40, rear_hand=-.18, grip_height=1.24, pack=False, lateral=0):
    """Original soldier with a static equipment pose, not an additional simulated person."""
    materials = soldier_materials()
    skin = materials['skin']
    skin.diffuse_color = (.55, .34, .22, 1)
    for material in materials.values():
        material.use_nodes = True
        shader = material.node_tree.nodes.get('Principled BSDF')
        shader.inputs['Base Color'].default_value = material.diffuse_color
        shader.inputs['Roughness'].default_value = .82
    body = group('Operator clothing', parent)
    face = group('Operator face', parent)
    torso(materials, body)
    legs(materials, body, -1)
    legs(materials, body, 1)
    throwaway = group('Temporary hand pose', parent)
    face_and_hands(materials, face, throwaway)
    for obj in list(throwaway.children):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.objects.remove(throwaway, do_unlink=True)
    for side, y in [(-1, front_hand), (1, rear_hand)]:
        shoulder = (side * .219, 0, 1.399)
        elbow = (side * .27, -.12, 1.17)
        z = grip_height[0 if side < 0 else 1] if isinstance(grip_height, tuple) else grip_height
        hand = (lateral + side * .045, y, z)
        if side < 0:
            elbow = ((shoulder[0] + hand[0]) / 2 - .025, y / 2,
                     (shoulder[2] + z) / 2 - .06)
        if pack:
            elbow = (side * .24, 0, 1.13)
            hand = (side * .23, -.04, .92)
        cylinder('Operator upper sleeve', shoulder, elbow, .062, materials['cloth'], 12, radius2=.050, parent=body)
        cylinder('Operator forearm', elbow, hand, .050, materials['cloth'], 12, radius2=.036, parent=body)
        sphere('Operator shoulder cap', shoulder, (.070, .07, .075), materials['cloth'], body, 16, 8)
        sphere('Operator glove', hand, (.043, .055, .037), materials['webbing'], body, 16, 8)
    # Reuse the original soldier prototype's deterministic surface treatment.
    # Vertex colours preserve camouflage while adding no image download or texture.
    surfaces = prepare_surfaces({'torso': body, 'head': face})
    bake_operator_skin(face, surfaces[1])
    return materials


def bake_operator_skin(face, material):
    """Bake the source-only skin multiplier into glTF-compatible vertex colours."""
    nodes, links = material.node_tree.nodes, material.node_tree.links
    multiply = next(node for node in nodes if node.type == 'MIX_RGB')
    tint = tuple(multiply.inputs[2].default_value)
    for obj in face.children:
        for colour in obj.data.color_attributes['Color'].data:
            value = tuple(colour.color)
            colour.color = (*[value[index] * tint[index] for index in range(3)], value[3])
    vertex = next(node for node in nodes if node.type == 'VERTEX_COLOR')
    shader = nodes.get('Principled BSDF')
    links.new(vertex.outputs['Color'], shader.inputs['Base Color'])
    nodes.remove(multiply)


def operator_pivot(head, height=1.5):
    """Keep whole operator planted while placing its yaw pivot at the authored height."""
    # Operator builders initially use world-like coordinates beneath an origin pivot.
    for obj in head.children:
        obj.location.z -= height
    head.location.z = height


def grip(materials, parent, y=.0, z=.0):
    profile('Pistol grip exterior', [(y, z), (y + .055, z), (y + .10, z - .15),
                                  (y + .035, z - .17)], .037, materials['rubber'], parent, .006)
    tube('Trigger guard exterior', [(-.022, y - .09, z + .015), (-.022, y - .09, z - .05),
                                   (-.022, y + .015, z - .05), (-.022, y + .025, z)], .006, materials['dark'], parent)


def sight(materials, parent, y, z):
    box('Accessory sight base', (0, y, z), (.045, .075, .025), materials['dark'], .004, parent)
    box('Sight hood', (0, y, z + .039), (.048, .043, .056), materials['metal'], .007, parent)
    box('Sight front glass', (0, y - .023, z + .039), (.033, .003, .038), materials['lens'], .003, parent)

"""Deterministic vertex colours, with no downloaded imagery or texture requests."""
import math
import bpy
import bmesh
from mathutils import Vector

PALETTE = [0xA69876, 0x80724F, 0x646445, 0x4C442F, 0xB4AD89]
COLOURS = {'cloth': 0x80724F, 'webbing': 0x6F644A, 'pouch': 0x827451,
           'boot': 0x554536, 'rubber': 0x292A25, 'lace': 0x897C60,
           'fold': 0x71694D, 'dark': 0x252A27, 'metal': 0x424A48,
           'skin': 0xFFFFFF, 'shade': 0x897D70, 'eye': 0xD4D0BD,
           'lens': 0x243D3F, 'pack': 0x5A6649}


def rgb(value):
    def linear(v):
        v /= 255
        return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return tuple(linear((value >> shift) & 255) for shift in (16, 8, 0))


def make_materials():
    materials = {}
    for key, colour in COLOURS.items():
        material = bpy.data.materials.new('Authoring ' + key)
        material.diffuse_color = (*rgb(colour), 1)
        material['colour_key'] = key
        materials[key] = material
    return materials


def vertex_material(skin=False):
    material = bpy.data.materials.new('Soldier skin tint' if skin else 'Soldier vertex surface')
    material.use_nodes = True
    shader = material.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value = .86
    shader.inputs['Metallic'].default_value = .02
    colour = material.node_tree.nodes.new('ShaderNodeVertexColor')
    colour.layer_name = 'Color'
    if skin:
        multiply = material.node_tree.nodes.new('ShaderNodeMixRGB')
        multiply.blend_type = 'MULTIPLY'
        multiply.inputs[0].default_value = 1
        multiply.inputs[2].default_value = (*rgb(0xD9A47E), 1)
        material.node_tree.links.new(colour.outputs['Color'], multiply.inputs[1])
        material.node_tree.links.new(multiply.outputs[0], shader.inputs['Base Color'])
    else:
        material.node_tree.links.new(colour.outputs['Color'], shader.inputs['Base Color'])
    return material


def sample(key, point):
    x, y, z = point
    if key == 'cloth':
        # An original mottled woodland palette, not a copied camouflage print.
        field = math.sin(x * 43 + math.sin(z * 19) * 2) + math.cos(y * 31 + z * 39) + .6 * math.sin((x - y) * 73)
        index = 0 if field > 1.35 else 4 if field > .8 else 1 if field > 0 else 2 if field > -1.4 else 3
        colour = rgb(PALETTE[index])
    else:
        colour = rgb(COLOURS[key])
    grain = 1 + .025 * math.sin(x * 713 + y * 397 + z * 557)
    return (*[min(1, max(0, value * grain)) for value in colour], 1)


def prepare_surfaces(groups):
    """Keep editable separate parts, with evaluated modifiers and consistent normals."""
    common = vertex_material(), vertex_material(True)
    for name, group in groups.items():
        for obj in list(group.children):
            key = obj.data.materials[0]['colour_key']
            bpy.ops.object.select_all(action='DESELECT')
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.convert(target='MESH')
            obj = bpy.context.object
            editable = bmesh.new()
            editable.from_mesh(obj.data)
            bmesh.ops.recalc_face_normals(editable, faces=list(editable.faces))
            editable.to_mesh(obj.data)
            editable.free()
            colour = obj.data.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='POINT')
            for vertex in obj.data.vertices:
                colour.data[vertex.index].color = sample(key, obj.matrix_world @ vertex.co)
            obj.data.color_attributes.active_color_index = 0
            obj.data.color_attributes.render_color_index = 0
            obj.data.materials.clear()
            obj.data.materials.append(common[name in {'head', 'hands'}])
    return common


def combine_segments(groups, root, materials):
    """Seven geometry batches, each located at its own native editable joint."""
    combined = []
    for name, group in groups.items():
        vertices, faces, colours, smooth = [], [], [], []
        origin = group.matrix_world.translation.copy()
        for obj in list(group.children):
            base = len(vertices)
            vertices.extend(tuple(obj.matrix_world @ vertex.co - origin) for vertex in obj.data.vertices)
            colours.extend(tuple(entry.color) for entry in obj.data.color_attributes['Color'].data)
            faces.extend(tuple(base + index for index in face.vertices) for face in obj.data.polygons)
            smooth.extend(face.use_smooth for face in obj.data.polygons)
        data = bpy.data.meshes.new(f'soldier_{name}_surface')
        data.from_pydata(vertices, [], faces)
        data.update()
        colour = data.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='POINT')
        for target, value in zip(colour.data, colours):
            target.color = value
        data.color_attributes.active_color_index = 0
        data.color_attributes.render_color_index = 0
        for face, value in zip(data.polygons, smooth):
            face.use_smooth = value
        obj = bpy.data.objects.new(f'soldier_{name}', data)
        bpy.context.collection.objects.link(obj)
        obj.parent = root
        obj.location = origin
        obj['pivot_gltf'] = group['pivot_gltf']
        obj['optional'] = name == 'manpack'
        data.materials.append(materials[name in {'head', 'hands'}])
        combined.append(obj)
        for child in list(group.children):
            bpy.data.objects.remove(child, do_unlink=True)
        bpy.data.objects.remove(group, do_unlink=True)
    return combined

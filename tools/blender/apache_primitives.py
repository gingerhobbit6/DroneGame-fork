"""Small modelling operations shared by the Apache asset builder, in metres."""

import math

import bpy
from mathutils import Vector


def finish(obj, name, mat, parent=None, bevel=0, smooth=False):
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    if bevel:
        modifier = obj.modifiers.new("Manufactured edges", "BEVEL")
        modifier.width = bevel
        modifier.segments = 2
    if smooth:
        for face in obj.data.polygons:
            face.use_smooth = True
    return obj


def mesh(name, verts, faces, mat, bevel=0, smooth=False, parent=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    # Planar coordinates in metres give every component a consistent paint grain.
    uv = data.uv_layers.new(name="Surface")
    for face in data.polygons:
        axis = max(range(3), key=lambda i: abs(face.normal[i]))
        axes = [i for i in range(3) if i != axis]
        for loop_index in face.loop_indices:
            point = data.vertices[data.loops[loop_index].vertex_index].co
            uv.data[loop_index].uv = (point[axes[0]] * 0.65, point[axes[1]] * 0.65)
    return finish(obj, name, mat, parent, bevel, smooth)


def box(name, loc, size, mat, bevel=0.02, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(obj, name, mat, parent, bevel)


def cylinder(name, a, b, radius, mat, vertices=16, radius2=None, parent=None):
    start, end = Vector(a), Vector(b)
    delta = end - start
    bpy.ops.mesh.primitive_cone_add(
        vertices=vertices, radius1=radius,
        radius2=radius if radius2 is None else radius2,
        depth=delta.length, location=(start + end) / 2,
    )
    obj = bpy.context.object
    obj.rotation_euler = delta.to_track_quat("Z", "Y").to_euler()
    return finish(obj, name, mat, parent, smooth=True)


def sphere(name, loc, scale, mat, parent=None, segments=24, rings=12):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=segments, ring_count=rings, radius=1, location=loc,
    )
    obj = bpy.context.object
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(obj, name, mat, parent, smooth=True)


def tube(name, points, radius, mat, parent=None):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 1
    curve.bevel_depth = radius
    curve.bevel_resolution = 1
    line = curve.splines.new("POLY")
    line.points.add(len(points) - 1)
    for point, co in zip(line.points, points):
        point.co = (*co, 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def loft(name, sections, mat, parent=None, segments=12):
    """Join elliptical sections (y, half-width, centre-z, half-height)."""
    verts = []
    for y, width, z, height in sections:
        for i in range(segments):
            angle = 2 * math.pi * i / segments
            verts.append((width * math.cos(angle), y, z + height * math.sin(angle)))
    faces = [tuple(reversed(range(segments)))]
    for row in range(len(sections) - 1):
        for i in range(segments):
            j = (i + 1) % segments
            faces.append((row * segments + i, row * segments + j,
                          (row + 1) * segments + j, (row + 1) * segments + i))
    faces.append(tuple((len(sections) - 1) * segments + i for i in range(segments)))
    return mesh(name, verts, faces, mat, bevel=0.035, parent=parent)


def plate(name, outline, thickness, mat, parent=None):
    """Extrude a horizontal polygon, with outline points in world coordinates."""
    n = len(outline)
    verts = [(x, y, z - thickness / 2) for x, y, z in outline]
    verts += [(x, y, z + thickness / 2) for x, y, z in outline]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return mesh(name, verts, faces, mat, bevel=0.018, parent=parent)


def label(name, text, loc, size, mat, rotation, parent=None):
    font = bpy.data.curves.new(name, "FONT")
    font.body = text
    font.size = size
    font.align_x = "CENTER"
    font.extrude = 0.0005
    obj = bpy.data.objects.new(name, font)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rotation
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def consolidate(root):
    """Apply authoring modifiers and batch static surfaces by material and pivot."""
    groups = {}
    for obj in list(root.children_recursive):
        if obj.type not in {"MESH", "CURVE", "FONT"}:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.convert(target="MESH")
        mat = obj.data.materials[0] if obj.data.materials else None
        groups.setdefault((obj.parent, mat), []).append(obj)
    for (parent, mat), objects in groups.items():
        bpy.ops.object.select_all(action="DESELECT")
        for obj in objects:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = objects[0]
        if len(objects) > 1:
            bpy.ops.object.join()
        obj = bpy.context.object
        obj.name = f"{parent.name}_{mat.name if mat else 'surface'}"
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        # Recalculate after joining mirrored sections, avoiding invisible inside-out panels.
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode="OBJECT")

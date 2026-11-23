"""Small-aircraft studio, kept outside the selected game-asset export."""

import bpy
from mathutils import Vector


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def asset_bounds(root):
    """Read evaluated surface vertices, avoiding coarse curve bounding boxes."""
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    corners = []
    for obj in root.children_recursive:
        if obj.type in {"MESH", "CURVE", "FONT"}:
            evaluated = obj.evaluated_get(graph)
            surface = evaluated.to_mesh()
            try:
                if surface:
                    corners.extend(evaluated.matrix_world @ point.co for point in surface.vertices)
            finally:
                evaluated.to_mesh_clear()
    if not corners:
        raise ValueError("An aircraft must contain visible geometry")
    lower = Vector(tuple(min(point[i] for point in corners) for i in range(3)))
    upper = Vector(tuple(max(point[i] for point in corners) for i in range(3)))
    return {"centre": tuple((lower + upper) / 2), "size": tuple(upper - lower), "minimum": tuple(lower)}


def studio(variant, bounds, grounded=False):
    scene = bpy.context.scene
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (.66, .70, .75, 1)
    background.inputs["Strength"].default_value = .35
    centre, extent = Vector(bounds["centre"]), max(bounds["size"])
    factor = extent / 3.5
    floor_height = bounds["minimum"][2] - (.001 * extent if grounded else .20 * factor)
    bpy.ops.mesh.primitive_plane_add(size=max(80, extent * 6), location=(0, 0, floor_height))
    floor = bpy.context.object
    floor.name = "Studio floor, excluded from game export"
    material = bpy.data.materials.new("Studio warm neutral")
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (.42, .41, .38, 1)
    shader.inputs["Roughness"].default_value = .9
    floor.data.materials.append(material)
    for name, location, power, size, colour in [
        ("Soft key", (2, -3, 5), 430, 4, (1, .92, .81)),
        ("Cool fill", (-3, -1, 3), 280, 3, (.77, .86, 1)),
        ("Trailing edge rim", (1, 4, 4), 520, 3, (1, .97, .91)),
    ]:
        data = bpy.data.lights.new(name, "AREA")
        data.energy, data.shape, data.size, data.color = power * factor ** 2, "DISK", size * factor, colour
        light = bpy.data.objects.new(name, data)
        bpy.context.collection.objects.link(light)
        light.location = centre + (Vector(location) - Vector((0, 0, .7))) * factor
        aim(light, centre)
    data = bpy.data.cameras.new("Presentation")
    camera = bpy.data.objects.new("Presentation", data)
    bpy.context.collection.objects.link(camera)
    camera.location = centre + Vector((-4.7 if variant == 'merlin' else 4.7, -5.8, 3.2)) * factor
    data.type = "ORTHO"
    data.ortho_scale = extent * 1.38
    aim(camera, centre)
    scene.camera = camera
    scene.render.resolution_x, scene.render.resolution_y = 1800, 1200
    # Tall or nearly square vehicles need more vertical room than a span rule.
    # Fit all eight bounds corners in the presentation camera's local plane.
    rotation = camera.rotation_euler.to_quaternion().conjugated()
    half = Vector(bounds["size"]) * .5
    corners = [rotation @ Vector((x * half.x, y * half.y, z * half.z))
               for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    aspect = scene.render.resolution_x / scene.render.resolution_y
    projected = 2 * max(max(abs(point.x) for point in corners),
                        max(abs(point.y) for point in corners) * aspect)
    data.ortho_scale = max(data.ortho_scale, projected * 1.08)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising = 64, True
    try:
        preferences = bpy.context.preferences.addons["cycles"].preferences
        preferences.compute_device_type = "OPTIX"
        preferences.get_devices()
        for device in preferences.devices:
            device.use = device.type == "OPTIX"
        if any(device.use for device in preferences.devices):
            scene.cycles.device = "GPU"
    except (KeyError, TypeError, RuntimeError):
        pass
    return camera


def reference_views(camera, destination, variant, bounds):
    """Level orthographic views expose silhouette errors hidden by perspective."""
    scene = bpy.context.scene
    floor = bpy.data.objects.get("Studio floor, excluded from game export")
    floor.hide_render = True
    scene.render.resolution_x, scene.render.resolution_y = 1600, 900
    scene.cycles.samples = 32
    centre, size = Vector(bounds["centre"]), bounds["size"]
    distance = max(size) * 3
    aspect = scene.render.resolution_x / scene.render.resolution_y
    for name, offset, width in [
        ("front-proof", (0, -distance, 0), size[0]),
        ("side-proof", (-distance if variant == 'merlin' else distance, 0, 0), size[1]),
    ]:
        camera.location = centre + Vector(offset)
        camera.data.ortho_scale = max(width, size[2] * aspect) * 1.15
        aim(camera, centre)
        scene.render.filepath = str(destination / f"{variant}-{name}.png")
        bpy.ops.render.render(write_still=True)
    floor.hide_render = False

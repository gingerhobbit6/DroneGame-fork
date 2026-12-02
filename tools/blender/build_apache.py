"""Build the original Apache asset, its editable Blender source and optional render.

Run Blender with --background --factory-startup --disable-autoexec
--python-exit-code 1 --python tools/blender/build_apache.py -- --render.
"""

import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apache_airframe import build_airframe
from apache_equipment import build_equipment
from apache_materials import make_materials
from apache_primitives import consolidate

REPO = Path(__file__).resolve().parents[2]
SOURCE = REPO / "art" / "apache"
PUBLIC = REPO / "frontend" / "public" / "assets" / "apache"


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def studio():
    scene = bpy.context.scene
    scene.world.color = (.3, .3, .3)
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (.55, .59, .65, 1)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = .35
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.015))
    ground = bpy.context.object
    ground.name = "Studio ground (not exported)"
    material = bpy.data.materials.new("Warm neutral floor")
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (.34, .35, .33, 1)
    shader.inputs["Roughness"].default_value = .85
    ground.data.materials.append(material)
    for name, location, power, size, colour in [
        ("Large soft key", (5, -7, 12), 2400, 8, (1, .88, .72)),
        ("Cool fill", (-7, -2, 7), 1700, 7, (.68, .79, 1)),
        ("Tail rim", (2, 8, 10), 2800, 6, (1, .94, .81)),
    ]:
        data = bpy.data.lights.new(name, "AREA")
        data.energy, data.shape, data.size, data.color = power, "DISK", size, colour
        light = bpy.data.objects.new(name, data)
        bpy.context.collection.objects.link(light)
        light.location = location
        aim(light, (0, 1, 1.5))
    data = bpy.data.cameras.new("Presentation")
    camera = bpy.data.objects.new("Presentation", data)
    bpy.context.collection.objects.link(camera)
    camera.location = (17, -20, 10)
    data.type = "ORTHO"
    data.ortho_scale = 19
    aim(camera, (0, 1, 1.8))
    scene.camera = camera
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    try:
        preferences = bpy.context.preferences.addons["cycles"].preferences
        preferences.compute_device_type = "OPTIX"
        preferences.get_devices()
        gpu = False
        for device in preferences.devices:
            device.use = device.type == "OPTIX"
            gpu |= device.use
        if gpu:
            scene.cycles.device = "GPU"
    except (KeyError, TypeError, RuntimeError):
        pass  # CPU rendering remains available with the same saved scene.


def build(render=False):
    SOURCE.mkdir(parents=True, exist_ok=True)
    PUBLIC.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1
    materials = make_materials(SOURCE / "textures")
    root = bpy.data.objects.new("Apache", None)
    bpy.context.collection.objects.link(root)
    root["asset"] = "Apache visual study"
    root["provenance"] = "Original scripted modelling from public visual references; approximate geometry."
    build_airframe(materials, root)
    rotors = build_equipment(materials, root)
    consolidate(root)
    # Named pivots are exported; animation remains a lightweight runtime operation.
    rotors["main_rotor"]["axis"] = "y"
    rotors["tail_rotor"]["axis"] = "x"
    bpy.ops.object.select_all(action="DESELECT")
    root.select_set(True)
    objects = list(root.children_recursive)
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = root
    path = PUBLIC / "apache.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", use_selection=True,
        export_yup=True, export_apply=True, export_extras=True,
        export_animations=False, export_cameras=False, export_lights=False,
        export_materials="EXPORT", export_image_format="AUTO",
    )
    triangles = 0
    for obj in objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            triangles += len(obj.data.loop_triangles)
    manifest = {
        "name": "AH-64E Apache visual study", "generator": f"Blender {bpy.app.version_string}",
        "units": "metres", "up": "+Y", "forward": "+Z",
        "triangles": triangles, "meshes": sum(o.type == "MESH" for o in objects),
        "bytes": path.stat().st_size, "rotors": {"main_rotor": "Y", "tail_rotor": "X"},
        "reference": "https://www.boeing.com/defense/military-rotorcraft/ah-64-apache",
        "configurationReference": "Boeing photograph of the AH-64E Version 6.5 first flight, plus current E-model photographs.",
        "provenance": "Original geometry and procedural textures. Reference photographs are not distributed.",
        "limitations": "Approximate visual study, not a surveyed reproduction. No LODs or game simulation behaviour yet.",
    }
    (PUBLIC / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    studio()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "apache.blend"))
    if render:
        destination = REPO / "output" / "apache"
        destination.mkdir(parents=True, exist_ok=True)
        bpy.context.scene.render.filepath = str(destination / "apache-studio.png")
        bpy.ops.render.render(write_still=True)
    print("APACHE_BUILD " + json.dumps(manifest))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--render", action="store_true")
    arguments = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build(parser.parse_args(arguments).render)

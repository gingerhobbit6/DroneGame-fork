"""Reproduce the photographed drone visual studies from original geometry.

blender --background --factory-startup --disable-autoexec --python-exit-code 1
--python tools/blender/build_drones.py -- --asset all --render
"""

import argparse
import importlib
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apache_primitives import consolidate
from drone_materials import make_materials
from drone_studio import aim, asset_bounds, reference_views, studio
from drone_catalogue import ASSETS

REPO = Path(__file__).resolve().parents[2]


def build(variant, render=False):
    spec = ASSETS[variant]
    source = REPO / "art" / variant
    public = REPO / "frontend" / "public" / "assets" / variant
    source.mkdir(parents=True, exist_ok=True)
    public.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    # Drop orphaned images/materials between independent builds to keep files small.
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1
    root = bpy.data.objects.new(spec["name"], None)
    bpy.context.collection.objects.link(root)
    root["asset"] = spec["name"] + " visual study"
    root["provenance"] = "Original exterior geometry from public photographic references."
    builder = spec["build"]
    if isinstance(builder, str):
        module, function = builder.split(":")
        builder = getattr(importlib.import_module(module), function)
    moving = builder(make_materials(source / "textures", variant), root)
    if set(moving) != set(spec["motions"]):
        raise ValueError(f"{variant}: moving parts differ from the catalogue")
    for name, pivot in moving.items():
        if pivot.name != name or pivot not in root.children_recursive:
            raise ValueError(f"{variant}: missing named pivot {name}")
        pivot["axis"] = spec["motions"][name].lower()
    bounds = asset_bounds(root)
    camera = studio(variant, bounds, grounded=spec.get("grounded", False))
    # Preserve individual authoring parts in the editable source. The export is batched.
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(source / f"{variant}.blend"))
    consolidate(root)
    bounds = asset_bounds(root)
    bpy.ops.object.select_all(action="DESELECT")
    root.select_set(True)
    objects = list(root.children_recursive)
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = root
    path = public / f"{variant}.glb"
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
        "name": spec["name"] + " visual study", "generator": f"Blender {bpy.app.version_string}",
        "units": "metres", "up": "+Y", "forward": "+Z",
        "category": spec.get("category", "aircraft"),
        "triangles": triangles, "meshes": sum(obj.type == "MESH" for obj in objects),
        "bytes": path.stat().st_size, "rotors": spec["motions"],
        "dimensions": {"span": bounds["size"][0], "length": bounds["size"][1], "height": bounds["size"][2]},
        "configuration": spec["configuration"], "references": spec["references"],
        "provenance": "Original geometry and procedural textures; reference photographs are not distributed.",
        "limitations": "Approximate external visual study. No surveyed CAD, internal systems, LODs or simulation changes.",
    }
    for key in ("equipment", "articulation"):
        if key in spec:
            manifest[key] = spec[key]
    (public / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    if render:
        destination = REPO / "output" / spec.get("render_directory", "drones")
        destination.mkdir(parents=True, exist_ok=True)
        scene = bpy.context.scene
        scene.render.filepath = str(destination / f"{variant}-studio.png")
        bpy.ops.render.render(write_still=True)
        centre, size = bounds["centre"], bounds["size"]
        camera.location = (centre[0], centre[1] - .0001, centre[2] + max(size) * 3)
        camera.data.ortho_scale = max(size[0], size[1] * 1.5) * 1.14
        aim(camera, centre)
        scene.render.filepath = str(destination / f"{variant}-top.png")
        bpy.ops.render.render(write_still=True)
        reference_views(camera, destination, variant, bounds)
    print("DRONE_BUILD " + json.dumps(manifest), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asset", choices=["all", *ASSETS], default="all")
    parser.add_argument("--render", action="store_true")
    arguments = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    options = parser.parse_args(arguments)
    for asset in ASSETS if options.asset == "all" else [options.asset]:
        build(asset, options.render)

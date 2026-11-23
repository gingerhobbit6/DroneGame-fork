"""Matched before/after GLB views and standalone payload review images."""
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from drone_studio import asset_bounds, studio


REPO = Path(__file__).resolve().parents[2]
EVIDENCE = REPO / "output/mounting/assets"


def imported_scene(asset_id, path):
    bpy.ops.wm.open_mainfile(filepath=str(REPO / f"art/{asset_id}/{asset_id}.blend"),
                           load_ui=False, use_scripts=False)
    root = next(obj for obj in bpy.context.scene.objects if obj.get("asset"))
    for obj in list(root.children_recursive) + [root]:
        bpy.data.objects.remove(obj, do_unlink=True)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    imported = set(bpy.data.objects) - before
    return imported


def render(path):
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = 1080, 720
    scene.render.resolution_percentage = 100
    scene.cycles.samples = 24
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


for asset_id in ("jammer_jupiter", "jammer_sf"):
    for label, path in (
        ("before", EVIDENCE / f"{asset_id}-before.glb"),
        ("after", REPO / f"frontend/public/game-assets/{asset_id}.glb"),
    ):
        imported = imported_scene(asset_id, path)
        render(EVIDENCE / f"{asset_id}-{label}.png")
        if label == "after":
            payload = next(obj for obj in imported if obj.name == "equipment_payload")
            retained = set(payload.children_recursive)
            for obj in imported:
                if obj.type == "MESH" and obj not in retained:
                    obj.hide_render = True
            for obj in list(bpy.data.objects):
                if obj.type in {"CAMERA", "LIGHT"} or obj.name.startswith("Studio floor"):
                    bpy.data.objects.remove(obj, do_unlink=True)
            studio(asset_id, asset_bounds(payload), grounded=True)
            render(EVIDENCE / f"{asset_id}-payload.png")

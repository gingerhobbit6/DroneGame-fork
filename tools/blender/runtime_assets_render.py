"""Compare original and compact surfaces with identical saved studio cameras."""
import argparse
import json
from pathlib import Path
import sys

import bpy

REPO = Path(__file__).resolve().parents[2]
DESTINATION = REPO / "output/integration/assets"


def render_pair(asset_id):
    bpy.ops.wm.open_mainfile(filepath=str(REPO / f"art/{asset_id}/{asset_id}.blend"),
                             load_ui=False, use_scripts=False)
    source = next(obj for obj in bpy.context.scene.objects if obj.type == "EMPTY" and obj.get("asset"))
    original = [source, *source.children_recursive]
    scene = bpy.context.scene
    scene.render.resolution_percentage = 50
    scene.cycles.samples = 16
    scene.render.filepath = str(DESTINATION / f"{asset_id}-original.png")
    bpy.ops.render.render(write_still=True)
    for obj in original:
        obj.hide_render = True
    bpy.ops.import_scene.gltf(filepath=str(REPO / f"frontend/public/game-assets/{asset_id}.glb"))
    scene.render.filepath = str(DESTINATION / f"{asset_id}-runtime.png")
    bpy.ops.render.render(write_still=True)
    print("RUNTIME_COMPARISON " + json.dumps({"id": asset_id, "images": 2}), flush=True)


parser = argparse.ArgumentParser()
parser.add_argument("--assets", default="mini4pro,mule,gun_skyranger,camm")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
for asset in args.assets.split(","):
    render_pair(asset)

"""Build selected original assets and compact visual-review proofs.

Run with Blender's background Python runner, then pass --asset id,id.
This never opens or rewrites other Blender sources.
"""

import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_drones import ASSETS, build
from drone_studio import aim, asset_bounds


REPO = Path(__file__).resolve().parents[2]
DESTINATION = REPO / "output" / "equipment"


def proofs(asset_id):
    """Save a lit quarter view and level front/side silhouettes for review."""
    scene = bpy.context.scene
    roots = [obj for obj in scene.objects if obj.type == "EMPTY" and obj.get("asset")]
    if len(roots) != 1:
        raise ValueError(f"Expected one authored root for {asset_id}")
    bounds = asset_bounds(roots[0])
    centre, size = Vector(bounds["centre"]), bounds["size"]
    camera = scene.camera
    scene.render.resolution_x, scene.render.resolution_y = 1080, 720
    scene.cycles.samples = 24
    scene.render.filepath = str(DESTINATION / f"{asset_id}-studio.png")
    bpy.ops.render.render(write_still=True)
    floor = bpy.data.objects.get("Studio floor, excluded from game export")
    floor.hide_render = True
    scene.render.resolution_x, scene.render.resolution_y = 960, 720
    scene.cycles.samples = 16
    distance, aspect = max(size) * 3, 960 / 720
    for name, offset, width in [
        ("front", (0, -distance, 0), size[0]),
        ("side", (distance, 0, 0), size[1]),
    ]:
        camera.location = centre + Vector(offset)
        camera.data.ortho_scale = max(width, size[2] * aspect) * 1.15
        aim(camera, centre)
        scene.render.filepath = str(DESTINATION / f"{asset_id}-{name}.png")
        bpy.ops.render.render(write_still=True)
    floor.hide_render = False
    (DESTINATION / f"{asset_id}-bounds.json").write_text(
        json.dumps(bounds, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asset", required=True)
    parser.add_argument("--no-proofs", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    selected = args.asset.split(",")
    if len(set(selected)) != len(selected) or any(key not in ASSETS for key in selected):
        raise ValueError("Expected unique known catalogue identifiers")
    DESTINATION.mkdir(parents=True, exist_ok=True)
    for asset_id in selected:
        build(asset_id)
        if not args.no_proofs:
            proofs(asset_id)
        print(f"EQUIPMENT_PROOF {asset_id}", flush=True)


if __name__ == "__main__":
    main()

"""Read-only portability and common-root scaling checks for new Blender sources."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from drone_studio import asset_bounds
from equipment_catalogue_radio import RADIO_ASSETS
from equipment_catalogue_observation import OBSERVATION_ASSETS
from equipment_catalogue_jamming import JAMMING_ASSETS
from equipment_catalogue_remaining import REMAINING_ASSETS


REPO = Path(__file__).resolve().parents[2]
CATALOGUE = {**RADIO_ASSETS, **OBSERVATION_ASSETS, **JAMMING_ASSETS, **REMAINING_ASSETS}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inspect(asset_id):
    source = REPO / "art" / asset_id / f"{asset_id}.blend"
    before = digest(source)
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    roots = [obj for obj in bpy.context.scene.objects if obj.type == "EMPTY" and obj.get("asset")]
    assert len(roots) == 1, f"{asset_id}: one common editable root required"
    root = roots[0]
    spec = CATALOGUE[asset_id]
    assert bpy.context.scene.unit_settings.system == "METRIC"
    assert bpy.context.scene.unit_settings.scale_length == 1
    original = asset_bounds(root)
    assert all(value > 0 for value in original["size"])
    descendants = list(root.children_recursive)
    for name in spec["motions"]:
        assert any(obj.name == name for obj in descendants), f"Missing pivot {name}"
    if "equipment" in spec:
        for key in ("head", "support"):
            assert any(obj.name == spec["equipment"][key] for obj in descendants)
    images = set()
    for obj in descendants:
        if obj.type not in {"MESH", "CURVE", "FONT"}:
            continue
        for material in obj.data.materials:
            if material and material.use_nodes:
                images.update(node.image for node in material.node_tree.nodes
                              if node.type == "TEX_IMAGE" and node.image)
    # Constant PBR materials need no images; every image that is used must travel
    # with the editable source rather than depend on an author's local path.
    assert all(image.packed_file for image in images), f"{asset_id}: unpacked image"
    scale = root.scale.copy()
    for factor in (.25, 2):
        root.scale = scale * factor
        resized = asset_bounds(root)
        for measured, reference in zip(resized["size"], original["size"]):
            assert abs(measured - reference * factor) < 1e-4, f"{asset_id}: scaling drift"
    root.scale = scale
    assert digest(source) == before, f"Unexpected source write: {asset_id}"
    return {"id": asset_id, "sourceSha256": before, "dimensions": original["size"],
            "packedImages": len(images), "motions": list(spec["motions"]),
            "scaleFactors": [.25, 2], "sourceUnchanged": True}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asset")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    selected = args.asset.split(",") if args.asset else list(CATALOGUE)
    assert selected and all(asset_id in CATALOGUE for asset_id in selected)
    report = [inspect(asset_id) for asset_id in selected]
    destination = REPO / "output" / "equipment" / "source-validation.json"
    destination.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"validated": len(report), "report": str(destination)}), flush=True)


if __name__ == "__main__":
    main()

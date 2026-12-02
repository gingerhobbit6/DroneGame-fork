"""Create compact runtime derivatives without modifying original art or previews.

Prepare output/integration/assets/input.json with runtime_assets_prepare.mjs, then run:
blender --background --factory-startup --disable-autoexec --python-exit-code 1
--python tools/blender/runtime_assets.py -- --group non-mounted
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from drone_studio import asset_bounds

REPO = Path(__file__).resolve().parents[2]
EVIDENCE = REPO / "output/integration/assets"
PUBLIC = REPO / "frontend/public/game-assets"
REGISTRY = REPO / "frontend/src/render/asset-catalogue.json"
TARGET = 12000
LIMIT = 24000


def save_registry(registry):
    temporary = REGISTRY.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(registry, indent=2) + "\n", encoding="utf-8")
    temporary.replace(REGISTRY)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def input_digest(spec):
    return hashlib.sha256(json.dumps(spec, sort_keys=True).encode("utf-8")).hexdigest()


def builder_digest(spec):
    paths = [Path(__file__).resolve()]
    if spec["category"] == "equipment":
        paths.append(Path(__file__).with_name("runtime_assets_equipment.py"))
    elif spec["mounted"]:
        paths.append(Path(__file__).with_name("runtime_articulation.py"))
        paths.append(Path(__file__).with_name("runtime_payloads.py"))
    return hashlib.sha256(b"".join(path.read_bytes() for path in paths)).hexdigest()


def triangles(obj):
    obj.data.calc_loop_triangles()
    return len(obj.data.loop_triangles)


def mesh_objects(root):
    return [obj for obj in root.children_recursive if obj.type == "MESH"]


def convert_together(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.convert(target="MESH")


def consolidate_meshes(root):
    """Batch already-converted surfaces, retaining material slots and pivots."""
    groups = {}
    for obj in mesh_objects(root):
        material = obj.data.materials[0] if obj.data.materials else None
        groups.setdefault((obj.parent, material), []).append(obj)
    for (parent, material), objects in groups.items():
        bpy.ops.object.select_all(action="DESELECT")
        for obj in objects:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = objects[0]
        if len(objects) > 1:
            bpy.ops.object.join()
        obj = bpy.context.object
        obj.name = f"{parent.name}_{material.name if material else 'surface'}"
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode="OBJECT")


def simplify(root, category, extent):
    """Preserve separate small details while reducing excessive round/bevel faces."""
    target = 6000 if category == "equipment" else TARGET
    surfaces = [obj for obj in root.children_recursive if obj.type in {"MESH", "CURVE", "FONT"}]
    for obj in surfaces:
        for modifier in obj.modifiers:
            if modifier.type == "BEVEL":
                modifier.segments = 1
    convert_together(surfaces)
    meshes = mesh_objects(root)
    before = sum(triangles(obj) for obj in meshes)
    # Keep each small disconnected component. Dense tracked vehicles contain
    # hundreds of separate tread pieces, so use a lower per-piece floor there.
    minimum = 16 if sum(min(triangles(obj), 32) for obj in meshes) > target else 32
    def allowance(obj):
        if category == "vehicle":
            size = max(obj.dimensions)
            # Broad body panels must retain their closed bevel outlines. Round
            # wheel bodies need more faces than the small separate tread blocks.
            if obj.parent and obj.parent.name.startswith("wheel_"):
                name = obj.name.lower()
                if "tread" in name:
                    return 512 if triangles(obj) > 512 else minimum
                if "rib" in name or "ridge" in name:
                    return 128 if size > .25 else minimum
                if ("tyre" in name or "tire" in name) and size > .25:
                    return 512
                if size > .25:
                    return 128
            if size > extent * .10:
                return 96
        return minimum
    floors = {obj: min(triangles(obj), allowance(obj)) for obj in meshes}
    floor = sum(floors.values())
    # Eight-wheel assemblies can exceed the global allowance despite sensible
    # per-part floors. Share the excess between dense wheel surfaces, retaining
    # at least 128 faces per large wheel surface and protecting body panels.
    wheel_surfaces = [obj for obj in meshes if obj.parent and obj.parent.name.startswith("wheel_") and floors[obj] > 128]
    available = sum(floors[obj] - 128 for obj in wheel_surfaces)
    if floor > LIMIT - 400 and available:
        share = min(1.0, (floor - (LIMIT - 400)) / available)
        for obj in wheel_surfaces:
            floors[obj] -= (floors[obj] - 128) * share
        floor = sum(floors.values())
    reducible = before - floor
    fraction = min(1.0, max(0.0, (target - floor) / max(1, reducible)))
    for obj in meshes:
        count = triangles(obj)
        if count <= floors[obj] or fraction >= 1:
            continue
        wanted = floors[obj] + (count - floors[obj]) * fraction
        modifier = obj.modifiers.new("Runtime surface reduction", "DECIMATE")
        modifier.ratio = wanted / count
        modifier.use_collapse_triangulate = True
    convert_together(meshes)
    for obj in mesh_objects(root):
        if triangles(obj) == 0:
            raise ValueError(f"Simplification removed {obj.name}")
    consolidate_meshes(root)
    after = sum(triangles(obj) for obj in mesh_objects(root))
    if after > LIMIT:
        raise ValueError(f"Runtime geometry budget exceeded: {after} triangles")
    return before, after


def shrink_images(root):
    images = set()
    for obj in mesh_objects(root):
        for material in obj.data.materials:
            if material and material.use_nodes:
                images.update(node.image for node in material.node_tree.nodes
                              if node.type == "TEX_IMAGE" and node.image)
    for image in images:
        width, height = image.size
        if max(width, height) > 256:
            factor = 256 / max(width, height)
            image.scale(max(1, round(width * factor)), max(1, round(height * factor)))
        # Packing is in memory only. It must never save over the original file.
        image.pack()
    return [{"name": image.name, "size": list(image.size)} for image in images]


def gltf_bounds(bounds):
    lo = bounds["minimum"]
    hi = [lo[i] + bounds["size"][i] for i in range(3)]
    return [lo[0], lo[2], -hi[1]], [hi[0], hi[2], -lo[1]]


def exported_counts(document):
    def visit(index):
        node, count, meshes = document["nodes"][index], 0, 0
        if "mesh" in node:
            primitives = document["meshes"][node["mesh"]]["primitives"]
            meshes += len(primitives)
            count += sum(document["accessors"][part["indices"]]["count"] // 3 for part in primitives)
        for child in node.get("children", []):
            child_count, child_meshes = visit(child)
            count += child_count
            meshes += child_meshes
        return count, meshes
    roots = document["scenes"][document.get("scene", 0)]["nodes"]
    totals = [visit(index) for index in roots]
    return sum(row[0] for row in totals), sum(row[1] for row in totals)


def build(spec, render=False):
    asset_id = spec["id"]
    source = REPO / spec["source"]
    if digest(source) != spec["sourceSha256"]:
        raise ValueError(f"Source changed since preparation: {asset_id}")
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    roots = [obj for obj in bpy.context.scene.objects if obj.type == "EMPTY" and obj.get("asset")]
    if len(roots) != 1:
        raise ValueError(f"Expected one authored root for {asset_id}, found {len(roots)}")
    root = roots[0]
    original_bounds = asset_bounds(root)
    articulation = spec.get("articulation") or {}
    equipment_proof = None
    if spec["category"] == "equipment":
        from runtime_assets_equipment import validate_equipment, equipment_poses, check_pose_reduction
        equipment_proof = validate_equipment(root, spec)
        source_poses = equipment_poses(root, spec["equipment"])
    elif spec["mounted"]:
        from runtime_articulation import articulate
        articulation = articulate(asset_id, root)
    from runtime_payloads import prepare_payload, payload_descriptor
    payload = prepare_payload(asset_id, root)
    source_payload = payload_descriptor(payload) if payload else None
    before, count = simplify(root, spec["category"], max(original_bounds["size"]))
    reduced_payload = payload_descriptor(payload) if payload else None
    if source_payload:
        payload_drift = max(abs(a - b) for key in ("min", "max")
                            for a, b in zip(source_payload[key], reduced_payload[key]))
        if payload_drift > .025:
            raise ValueError(f"{asset_id}: payload silhouette drift {payload_drift} m")
    if equipment_proof:
        validate_equipment(root, spec)
        reduced_poses = equipment_poses(root, spec["equipment"])
        equipment_proof.update(sourcePoses=source_poses, reducedPoses=reduced_poses,
                               poseBoundsDrift=check_pose_reduction(source_poses, reduced_poses, max(original_bounds["size"])))
    images = shrink_images(root)
    bounds = asset_bounds(root)
    lower, upper = gltf_bounds(bounds)
    original_lower, original_upper = gltf_bounds(original_bounds)
    extent = max(original_bounds["size"])
    drift = max(abs(a - b) for a, b in zip(lower + upper, original_lower + original_upper))
    if drift > max(.025, extent * .015):
        raise ValueError(f"Outer silhouette drift too large: {asset_id}: {drift} m")
    for motion in spec["motions"]:
        if not any(obj.name == motion["name"] for obj in root.children_recursive):
            raise ValueError(f"Lost motion node {motion['name']}")
    bpy.ops.object.select_all(action="DESELECT")
    root.select_set(True)
    for obj in root.children_recursive:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = root
    path = PUBLIC / f"{asset_id}.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", use_selection=True,
        export_yup=True, export_apply=True, export_extras=False,
        export_animations=False, export_cameras=False, export_lights=False,
        export_materials="EXPORT", export_image_format="AUTO",
    )
    encoded = path.read_bytes()
    json_length = struct.unpack_from("<I", encoded, 12)[0]
    document = json.loads(encoded[20:20 + json_length])
    count, primitive_count = exported_counts(document)
    if count > LIMIT:
        raise ValueError(f"Exported runtime triangle budget exceeded: {count}")
    if digest(source) != spec["sourceSha256"] or digest(REPO / spec["reference"]) != spec["referenceSha256"]:
        raise ValueError(f"Original asset unexpectedly changed: {asset_id}")
    result = {
        "url": f"/game-assets/{asset_id}.glb", "triangles": count,
        "meshes": primitive_count, "min": lower, "max": upper,
        "motions": spec["motions"], "category": spec["category"], "bytes": path.stat().st_size,
    }
    if articulation:
        result["articulation"] = articulation
    if equipment_proof:
        result["equipment"] = spec["equipment"]
    if reduced_payload:
        result["mounting"] = reduced_payload
    evidence = {"id": asset_id, **result, "sourceSha256": spec["sourceSha256"],
                "builderSha256": builder_digest(spec), "inputSha256": input_digest(spec),
                "originalSha256": spec["referenceSha256"], "runtimeSha256": digest(path),
                "trianglesBeforeReduction": before, "boundsDriftMetres": drift, "images": images}
    if equipment_proof:
        evidence["equipmentValidation"] = equipment_proof
    if source_payload:
        evidence["payloadValidation"] = {"source": source_payload, "reduced": reduced_payload,
                                         "boundsDriftMetres": payload_drift, "restPosePreserved": True}
    (EVIDENCE / f"{asset_id}.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    if render:
        scene = bpy.context.scene
        scene.render.resolution_percentage = 50
        scene.cycles.samples = 16
        scene.render.filepath = str(EVIDENCE / f"{asset_id}-runtime.png")
        bpy.ops.render.render(write_still=True)
    print("RUNTIME_ASSET " + json.dumps({"id": asset_id, **result}), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--group", choices=["all", "non-mounted", "mounted", "vehicles", "equipment"], default="all")
    parser.add_argument("--asset")
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    inputs = json.loads((EVIDENCE / "input.json").read_text(encoding="utf-8"))
    if args.asset and any(asset_id not in inputs for asset_id in args.asset.split(",")):
        raise ValueError("Unknown asset ID requested")
    PUBLIC.mkdir(parents=True, exist_ok=True)
    registry = json.loads(REGISTRY.read_text(encoding="utf-8")) if REGISTRY.exists() else {}
    for asset_id, spec in inputs.items():
        if args.asset and asset_id not in args.asset.split(","):
            continue
        if args.group in {"non-mounted", "mounted"} and spec["mounted"] != (args.group == "mounted"):
            continue
        if args.group == "vehicles" and spec["category"] != "vehicle":
            continue
        if args.group == "equipment" and spec["category"] != "equipment":
            continue
        previous = EVIDENCE / f"{asset_id}.json"
        if args.resume and asset_id in registry and previous.exists():
            evidence = json.loads(previous.read_text(encoding="utf-8"))
            runtime = PUBLIC / f"{asset_id}.glb"
            if (runtime.exists() and digest(runtime) == evidence["runtimeSha256"]
                    and evidence.get("builderSha256") == builder_digest(spec)
                    and evidence.get("inputSha256") == input_digest(spec)
                    and digest(REPO / spec["source"]) == evidence["sourceSha256"]):
                print(f"RUNTIME_RESUME {asset_id}", flush=True)
                continue
        registry[asset_id] = build(spec, args.render)
        save_registry(registry)


if __name__ == "__main__":
    main()

"""Validate compact GLBs, actual transformed bounds and original-file hashes."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import struct

from PIL import Image

REPO = Path(__file__).resolve().parents[2]
EVIDENCE = REPO / "output/integration/assets"
FORMATS = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}
ITEMS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
IDENTITY = [[float(i == j) for j in range(4)] for i in range(4)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def multiply(a, b):
    return [[sum(a[r][k] * b[k][c] for k in range(4)) for c in range(4)] for r in range(4)]


def transform(node):
    if "matrix" in node:
        values = node["matrix"]
        return [[values[c * 4 + r] for c in range(4)] for r in range(4)]
    x, y, z, w = node.get("rotation", [0, 0, 0, 1])
    result = [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 0],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 0],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y), 0],
        [0, 0, 0, 1],
    ]
    for col, scale in enumerate(node.get("scale", [1, 1, 1])):
        for row in range(3):
            result[row][col] *= scale
    for row, value in enumerate(node.get("translation", [0, 0, 0])):
        result[row][3] = value
    return result


def read_glb(path):
    raw = path.read_bytes()
    assert struct.unpack_from("<III", raw) == (0x46546C67, 2, len(raw)), path
    cursor, chunks = 12, {}
    while cursor < len(raw):
        size, kind = struct.unpack_from("<II", raw, cursor)
        cursor += 8
        assert cursor + size <= len(raw), path
        chunks[kind] = raw[cursor:cursor + size]
        cursor += size
    return json.loads(chunks[0x4E4F534A]), chunks[0x004E4942]


def accessor(doc, binary, index):
    entry = doc["accessors"][index]
    assert "sparse" not in entry
    view = doc["bufferViews"][entry["bufferView"]]
    code = FORMATS[entry["componentType"]]
    form = struct.Struct("<" + code * ITEMS[entry["type"]])
    stride = view.get("byteStride", form.size)
    start = view.get("byteOffset", 0) + entry.get("byteOffset", 0)
    assert start + (entry["count"] - 1) * stride + form.size <= len(binary)
    return [form.unpack_from(binary, start + i * stride) for i in range(entry["count"])]


def rendered_counts(doc):
    def visit(index):
        node, count, meshes = doc["nodes"][index], 0, 0
        if "mesh" in node:
            primitives = doc["meshes"][node["mesh"]]["primitives"]
            meshes += len(primitives)
            count += sum(doc["accessors"][part["indices"]]["count"] // 3 for part in primitives)
        for child in node.get("children", []):
            child_count, child_meshes = visit(child)
            count += child_count
            meshes += child_meshes
        return count, meshes
    totals = [visit(index) for index in doc["scenes"][doc.get("scene", 0)]["nodes"]]
    return sum(row[0] for row in totals), sum(row[1] for row in totals)


def geometry_state(doc, binary, overrides=None):
    """Read real vertices in scene space, including shared mesh instances."""
    lo, hi = [math.inf] * 3, [-math.inf] * 3
    matrices = {}
    overrides = overrides or {}

    def visit(index, parent):
        node = doc["nodes"][index]
        name = node.get("name")
        matrix = multiply(parent, overrides.get(name, transform(node)))
        matrices[name] = matrix
        assert all(math.isfinite(v) for row in matrix for v in row)
        if "mesh" in node:
            for primitive in doc["meshes"][node["mesh"]]["primitives"]:
                assert primitive.get("mode", 4) == 4
                for point in accessor(doc, binary, primitive["attributes"]["POSITION"]):
                    for axis in range(3):
                        value = sum(matrix[axis][k] * point[k] for k in range(3)) + matrix[axis][3]
                        lo[axis] = min(lo[axis], value)
                        hi[axis] = max(hi[axis], value)
        for child in node.get("children", []):
            visit(child, matrix)

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        visit(root, IDENTITY)
    return {"min": lo, "max": hi, "matrices": matrices}


def matrix_error(a, b):
    return max(abs(x - y) for row_a, row_b in zip(a, b) for x, y in zip(row_a, row_b))


def inspect_equipment(asset_id, doc, binary, spec, entry, rest):
    """Verify exported pivots and independently recompute all reduced poses."""
    meta = entry["equipment"]
    assert meta == spec["equipment"] and entry.get("articulation", {}) == spec.get("articulation", {})
    assert meta["mode"] in {"mast", "fixed", "operator"}
    names = [node.get("name") for node in doc["nodes"]]
    for name in (meta["head"], meta["support"]):
        assert names.count(name) == 1, (asset_id, "missing equipment group", name)
    head, support = names.index(meta["head"]), names.index(meta["support"])
    parents = {child: index for index, node in enumerate(doc["nodes"]) for child in node.get("children", [])}
    assert parents.get(head) == parents.get(support) and head != support
    assert matrix_error(transform(doc["nodes"][parents[head]]), IDENTITY) < 1e-5
    assert matrix_error(transform(doc["nodes"][head]), transform({"translation": [0, meta["mountHeight"], 0]})) < 1e-5
    assert matrix_error(transform(doc["nodes"][support]), IDENTITY) < 1e-5
    panel = meta.get("panels")
    if panel:
        assert names.count(panel["node"]) == 1 and 0 < panel["width"] < 30
        index = names.index(panel["node"])
        assert parents[index] == head and matrix_error(transform(doc["nodes"][index]), IDENTITY) < 1e-5
    for index, node in enumerate(doc["nodes"]):
        if "mesh" not in node:
            continue
        ancestor = index
        while ancestor not in {head, support} and ancestor in parents:
            ancestor = parents[ancestor]
        assert ancestor in {head, support}, (asset_id, "surface outside equipment rig", node.get("name"))
    evidence = json.loads((EVIDENCE / f"{asset_id}.json").read_text(encoding="utf-8"))["equipmentValidation"]
    poses = {"rest": rest}
    turn = transform({"translation": [0, meta["mountHeight"], 0], "rotation": [0, math.sin(math.pi / 4), 0, math.cos(math.pi / 4)]})
    poses["yaw90"] = geometry_state(doc, binary, {meta["head"]: turn})
    if meta["mode"] == "mast":
        raised = transform({"translation": [0, meta["mountHeight"] + 1, 0]})
        poses["raised1m"] = geometry_state(doc, binary, {meta["head"]: raised})
    report = {}
    for pose, state in poses.items():
        assert matrix_error(state["matrices"][meta["support"]], rest["matrices"][meta["support"]]) < 1e-5
        expected = evidence["reducedPoses"][pose]
        error = max(abs(a - b) for key in ("min", "max") for a, b in zip(state[key], expected[key]))
        assert error < .001, (asset_id, pose, "posed GLB differs from reduced source", error)
        report[pose] = {"min": state["min"], "max": state["max"], "exportError": error}
    return report


def inspect(asset_id, spec, entry):
    path = REPO / "frontend/public" / entry["url"].lstrip("/")
    doc, binary = read_glb(path)
    assert path.stat().st_size == entry["bytes"] and entry["bytes"] <= 8 * 1024 * 1024
    assert not doc.get("animations") and not doc.get("skins") and not doc.get("cameras")
    assert all("uri" not in buffer for buffer in doc["buffers"])
    assert all(view.get("buffer", 0) == 0 for view in doc["bufferViews"])
    images = []
    for image in doc.get("images", []):
        assert "uri" not in image and image["mimeType"] in {"image/png", "image/jpeg"}
        view = doc["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        with Image.open(io.BytesIO(binary[start:start + view["byteLength"]])) as decoded:
            assert max(decoded.size) <= 256
            images.append(list(decoded.size))
    for index in range(len(doc["accessors"])):
        assert all(math.isfinite(v) for values in accessor(doc, binary, index) for v in values)
    count, meshes = rendered_counts(doc)
    assert count == entry["triangles"] and count <= 24000, (asset_id, count, entry["triangles"])
    assert meshes == entry["meshes"]
    names = [node.get("name") for node in doc["nodes"]]
    for motion in entry["motions"]:
        assert names.count(motion["name"]) == 1
    articulation = entry.get("articulation", {})
    for key in ["head", "spin", "raise"]:
        if articulation.get(key):
            assert names.count(articulation[key]) == 1
    emitter = articulation.get("emitter")
    if emitter:
        assert emitter["kind"] in {"beam", "launch", "gun"}
        assert len(emitter["position"]) == 3 and all(math.isfinite(v) for v in emitter["position"])
        assert emitter["node"] is None or names.count(emitter["node"]) == 1
    state = geometry_state(doc, binary)
    lo, hi, matrices = state["min"], state["max"], state["matrices"]
    error = max(abs(a - b) for a, b in zip(lo + hi, entry["min"] + entry["max"]))
    assert error < .001, (asset_id, "exported bounds mismatch", error)
    emitter_world = None
    if emitter:
        matrix = matrices[emitter["node"]] if emitter["node"] else IDENTITY
        emitter_world = [sum(matrix[axis][k] * emitter["position"][k] for k in range(3)) + matrix[axis][3]
                         for axis in range(3)]
        assert all(lo[i] - .05 <= emitter_world[i] <= hi[i] + .05 for i in range(3)), (asset_id, "emitter outside model")
    assert sha(REPO / spec["source"]) == spec["sourceSha256"]
    assert sha(REPO / spec["reference"]) == spec["referenceSha256"]
    assert sha(REPO / f"frontend/public/assets/{asset_id}/manifest.json") == spec["manifestSha256"]
    poses = inspect_equipment(asset_id, doc, binary, spec, entry, state) if entry["category"] == "equipment" else None
    payload = None
    if entry.get("mounting"):
        meta = entry["mounting"]
        assert set(meta) == {"node", "min", "max"} and meta["node"] == "equipment_payload"
        assert names.count(meta["node"]) == 1
        index = names.index(meta["node"])
        node = doc["nodes"][index]
        assert "mesh" not in node and "matrix" not in node
        assert node.get("rotation", [0, 0, 0, 1]) == [0, 0, 0, 1] and node.get("scale", [1, 1, 1]) == [1, 1, 1]
        local = geometry_state({**doc, "scenes": [{"nodes": [index]}], "scene": 0}, binary, {meta["node"]: IDENTITY})
        payload_error = max(abs(a - b) for key in ("min", "max") for a, b in zip(local[key], meta[key]))
        assert payload_error < .001, (asset_id, "payload local bounds mismatch", payload_error)
        assert all(0 < local["max"][i] - local["min"][i] < 120 for i in range(3))
        payload = {"min": local["min"], "max": local["max"], "boundsError": payload_error}
    return {"id": asset_id, "category": entry["category"], "triangles": count, "meshes": meshes, "bytes": entry["bytes"],
            "actualMin": lo, "actualMax": hi, "boundsError": error,
            "images": images, "motions": len(entry["motions"]), "articulation": articulation, "emitterWorld": emitter_world,
            "originalSourceAndExportUnchanged": True, "equipmentPoses": poses, "mountingPayload": payload}


def check_preserved_baseline(registry, updated_runtime):
    path = EVIDENCE / "baseline-77-before-equipment.json"
    if not path.exists():
        return {}
    baseline = json.loads(path.read_text(encoding="utf-8"))
    assert updated_runtime <= set(baseline), "Updated runtime IDs must exist in the retained baseline"
    for asset_id, previous in baseline.items():
        if asset_id not in updated_runtime:
            assert registry[asset_id] == previous["registry"], (asset_id, "previous runtime metadata changed")
        for key, path in {
            "runtimeSha256": f"frontend/public/game-assets/{asset_id}.glb",
            "sourceSha256": f"art/{asset_id}/{asset_id}.blend",
            "inspectionSha256": f"frontend/public/assets/{asset_id}/{asset_id}.glb",
            "manifestSha256": f"frontend/public/assets/{asset_id}/manifest.json",
        }.items():
            if key != "runtimeSha256" or asset_id not in updated_runtime:
                assert sha(REPO / path) == previous[key], (asset_id, "previous bytes changed", path)
    return {"preservedOriginalAssets": len(baseline) - len(updated_runtime),
            "preservedOriginalSources": len(baseline), "intentionalRuntimeUpdates": sorted(updated_runtime)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--updated-runtime", default="", help="Explicit intentional derivative changes; source hashes still checked")
    args = parser.parse_args()
    updated_runtime = set(filter(None, args.updated_runtime.split(",")))
    inputs = json.loads((EVIDENCE / "input.json").read_text(encoding="utf-8"))
    registry = json.loads((REPO / "frontend/src/render/asset-catalogue.json").read_text(encoding="utf-8"))
    assert set(inputs) == set(registry), "Runtime roster is incomplete"
    results = [inspect(asset_id, inputs[asset_id], entry) for asset_id, entry in registry.items()]
    summary = {"assets": len(results), "totalBytes": sum(row["bytes"] for row in results),
               "maxBytes": max(row["bytes"] for row in results),
               "maxTriangles": max(row["triangles"] for row in results),
               "maxMeshes": max(row["meshes"] for row in results),
               **check_preserved_baseline(registry, updated_runtime), "results": results}
    (EVIDENCE / "validation.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in summary.items() if key != "results"}))


if __name__ == "__main__":
    main()

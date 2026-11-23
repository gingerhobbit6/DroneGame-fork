"""Verify intentional payload derivatives against the captured 112-asset baseline."""
from collections import defaultdict
import hashlib
from itertools import permutations, product
import json
import math
from pathlib import Path

from runtime_assets_check import accessor, IDENTITY, multiply, read_glb, transform


REPO = Path(__file__).resolve().parents[2]
EVIDENCE = REPO / "output/mounting/assets"
UPDATED = {"jammer_jupiter", "jammer_sf"}
TOLERANCE = 2e-5


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def triangles(path):
    document, binary = read_glb(path)
    result = []

    def visit(index, parent):
        node = document["nodes"][index]
        matrix = multiply(parent, transform(node))
        if "mesh" in node:
            for primitive in document["meshes"][node["mesh"]]["primitives"]:
                points = accessor(document, binary, primitive["attributes"]["POSITION"])
                world = [tuple(sum(matrix[a][k] * point[k] for k in range(3)) + matrix[a][3]
                               for a in range(3)) for point in points]
                indices = [value[0] for value in accessor(document, binary, primitive["indices"])]
                result.extend(tuple(world[j] for j in indices[i:i + 3]) for i in range(0, len(indices), 3))
        for child in node.get("children", []):
            visit(child, matrix)

    for index in document["scenes"][document.get("scene", 0)]["nodes"]:
        visit(index, IDENTITY)
    return result


def compare_triangles(before, after):
    """Every original visible triangle must match, allowing float export noise."""
    assert len(before) == len(after)
    cell = TOLERANCE * 4
    key = lambda triangle: tuple(math.floor(sum(p[a] for p in triangle) / (3 * cell)) for a in range(3))
    buckets = defaultdict(list)
    for triangle in before:
        buckets[key(triangle)].append(triangle)
    maximum = 0
    for triangle in after:
        centre, match = key(triangle), None
        for offset in product((-1, 0, 1), repeat=3):
            bucket = buckets[tuple(centre[a] + offset[a] for a in range(3))]
            for index, original in enumerate(bucket):
                error = min(max(abs(a - b) for p, q in zip(triangle, order) for a, b in zip(p, q))
                            for order in permutations(original))
                if error <= TOLERANCE:
                    match = (bucket, index, error)
                    break
            if match:
                break
        assert match, "A visible triangle changed beyond export rounding tolerance"
        bucket, index, error = match
        bucket.pop(index)
        maximum = max(maximum, error)
    assert not any(buckets.values())
    return {"trianglesMatched": len(after), "maximumVertexDriftMetres": maximum}


def main():
    baseline = json.loads((EVIDENCE / "baseline-112.json").read_text())
    registry = json.loads((REPO / "frontend/src/render/asset-catalogue.json").read_text())
    assert set(registry) == set(baseline) and len(registry) == 112
    for asset_id, previous in baseline.items():
        for key, path in {
            "sourceSha256": f"art/{asset_id}/{asset_id}.blend",
            "inspectionSha256": f"frontend/public/assets/{asset_id}/{asset_id}.glb",
            "manifestSha256": f"frontend/public/assets/{asset_id}/manifest.json",
        }.items():
            assert sha(REPO / path) == previous[key], (asset_id, "original changed")
        if asset_id not in UPDATED:
            assert registry[asset_id] == previous["registry"], (asset_id, "unintended metadata change")
            assert sha(REPO / f"frontend/public/game-assets/{asset_id}.glb") == previous["runtimeSha256"]
    proof = {}
    for asset_id in sorted(UPDATED):
        before = EVIDENCE / f"{asset_id}-before.glb"
        assert sha(before) == baseline[asset_id]["runtimeSha256"]
        proof[asset_id] = compare_triangles(triangles(before), triangles(REPO / f"frontend/public/game-assets/{asset_id}.glb"))
        proof[asset_id]["mounting"] = registry[asset_id]["mounting"]
    result = {"originalSourcesAndInspectionSetsPreserved": 112, "runtimeAssetsPreserved": 110,
              "intentionalRuntimeUpdates": sorted(UPDATED), "geometry": proof}
    (EVIDENCE / "payload-proof.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()

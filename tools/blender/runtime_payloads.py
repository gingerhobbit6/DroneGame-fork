"""Separate fixed carrier payloads before material batching, on unsaved scenes.

Only original named rack/device surfaces move under the new parent. No hull,
wheel, geometry, dimensions or material changes are introduced by this helper.
"""
import math

import bpy
from mathutils import Vector

from runtime_articulation import _pivot


PAYLOAD_IDS = {"jammer_jupiter", "jammer_sf"}
RACK = (
    "Representative rack seated foot", "Representative rack upright",
    "Rack cosmetic foot fixing", "Representative rack diagonal brace",
    "Representative rack crossbar", "Representative closed equipment tray",
    "Equipment tray shallow edge",
)


def prepare_payload(asset_id, root):
    if asset_id not in PAYLOAD_IDS:
        return None
    before = {obj: obj.matrix_world.copy() for obj in root.children_recursive}
    names = RACK + (("Jupiter", "Representative Jupiter") if asset_id == "jammer_jupiter" else ("Sensofusion",))
    pivot = _pivot(root, root, "equipment_payload", (0, 1.735, .815), names)
    for obj, matrix in before.items():
        error = max(abs(a - b) for row_a, row_b in zip(matrix, obj.matrix_world)
                    for a, b in zip(row_a, row_b))
        if error > 2e-5:
            raise ValueError(f"{asset_id}: payload grouping moved {obj.name}: {error}")
    return pivot


def payload_descriptor(pivot):
    """Actual evaluated vertices, expressed in the exported payload-local frame."""
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    inverse = pivot.matrix_world.inverted()
    low, high = [math.inf] * 3, [-math.inf] * 3
    parts = 0
    for obj in pivot.children_recursive:
        if obj.type not in {"MESH", "CURVE", "FONT"}:
            continue
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        matrix = inverse @ evaluated.matrix_world
        for vertex in mesh.vertices:
            point = matrix @ vertex.co
            for axis in range(3):
                low[axis] = min(low[axis], point[axis])
                high[axis] = max(high[axis], point[axis])
        evaluated.to_mesh_clear()
        parts += 1
    if not parts or not all(math.isfinite(value) for value in low + high):
        raise ValueError("Payload has no finite mesh geometry")
    if sum(abs(value) for value in pivot.rotation_euler) > 1e-5 or (pivot.scale - Vector((1, 1, 1))).length > 1e-5:
        raise ValueError("Payload resting rotation/scale must be identity")
    return {"node": pivot.name, "min": [low[0], low[2], -high[1]],
            "max": [high[0], high[2], -low[1]]}

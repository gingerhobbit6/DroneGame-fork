"""Validate and preserve authored equipment rigs while reducing their surfaces.

Source pivots use Blender +Z up/-Y forward. Metadata is in exported glTF
metres, +Y up/+Z forward. This helper never saves or reparents original art.
"""
import math

import bpy
from mathutils import Matrix, Vector

from drone_studio import asset_bounds


def _near(actual, expected, label):
    error = max(abs(a - b) for row, target in zip(actual, expected) for a, b in zip(row, target))
    if error > 2e-5:
        raise ValueError(f"{label}: unexpected authored transform ({error})")


def _bounds(root):
    bounds = asset_bounds(root)
    lo = bounds["minimum"]
    hi = [lo[i] + bounds["size"][i] for i in range(3)]
    return {"min": [lo[0], lo[2], -hi[1]], "max": [hi[0], hi[2], -lo[1]]}


def _descends(obj, ancestor):
    while obj:
        if obj == ancestor:
            return True
        obj = obj.parent
    return False


def _point_within(point, bounds, tolerance=.05):
    return all(bounds["min"][i] - tolerance <= point[i] <= bounds["max"][i] + tolerance for i in range(3))


def validate_equipment(root, spec):
    """Check metadata against the source hierarchy without changing its pose."""
    meta = spec.get("equipment")
    if not meta or meta.get("mode") not in {"mast", "fixed", "operator"}:
        raise ValueError(f"{spec['id']}: missing equipment mode")
    height = meta.get("mountHeight")
    if type(height) not in (float, int) or not math.isfinite(height) or not 0 <= height <= 10:
        raise ValueError(f"{spec['id']}: invalid equipment mount height")
    if meta.get("head") != "equipment_head" or meta.get("support") != "equipment_mount":
        raise ValueError(f"{spec['id']}: invalid equipment group names")
    nodes = {obj.name: obj for obj in root.children_recursive}
    head, support = nodes.get(meta.get("head")), nodes.get(meta.get("support"))
    if not head or not support or head == support or any(obj.type != "EMPTY" or obj.parent != root for obj in (head, support)):
        raise ValueError(f"{spec['id']}: expected sibling head and support empties")
    _near(root.matrix_world, Matrix.Identity(4), f"{spec['id']} root")
    _near(head.matrix_local, Matrix.Translation((0, 0, height)), f"{spec['id']} head")
    _near(support.matrix_local, Matrix.Identity(4), f"{spec['id']} support")
    surfaces = [obj for obj in nodes.values() if obj.type in {"MESH", "CURVE", "FONT"}]
    if not any(_descends(obj, head) for obj in surfaces):
        raise ValueError(f"{spec['id']}: equipment head has no surfaces")
    if any(not _descends(obj, head) and not _descends(obj, support) for obj in surfaces):
        raise ValueError(f"{spec['id']}: surfaces outside equipment head/support")
    panel = meta.get("panels")
    if panel:
        obj = nodes.get(panel.get("node"))
        if not obj or obj.type != "EMPTY" or obj.parent != head or obj.name != "equipment_panel":
            raise ValueError(f"{spec['id']}: invalid equipment panel group")
        _near(obj.matrix_local, Matrix.Identity(4), f"{spec['id']} panel")
        width = panel.get("width")
        panel_bounds = _bounds(obj)
        if type(width) not in (float, int) or not .01 < width <= 10 or abs(panel_bounds["max"][0] - panel_bounds["min"][0] - width) > .025:
            raise ValueError(f"{spec['id']}: panel width differs from authored geometry")
    articulation = spec.get("articulation") or {}
    yaw = articulation.get("yawOffset", 0)
    if type(yaw) not in (float, int) or not math.isfinite(yaw):
        raise ValueError(f"{spec['id']}: invalid equipment aiming offset")
    if articulation.get("head") not in {None, head.name}:
        raise ValueError(f"{spec['id']}: aiming head differs from equipment head")
    for key in ("head", "spin", "raise"):
        name = articulation.get(key)
        if name and name not in nodes:
            raise ValueError(f"{spec['id']}: missing articulation pivot {name}")
    emitter = articulation.get("emitter")
    if emitter:
        point = emitter.get("position", [])
        if (emitter.get("kind") not in {"beam", "launch", "gun"} or emitter.get("node") != head.name
                or len(point) != 3 or not all(type(v) in (float, int) and math.isfinite(v) for v in point)):
            raise ValueError(f"{spec['id']}: invalid head-local equipment emitter")
        world = head.matrix_world @ Vector((point[0], -point[2], point[1]))
        if not _point_within([world.x, world.z, -world.y], _bounds(head)):
            raise ValueError(f"{spec['id']}: emitter outside head surfaces")
    return {"head": head.name, "support": support.name, "mode": meta["mode"],
            "mountHeight": height, "surfaceObjects": len(surfaces)}


def equipment_poses(root, meta):
    """Record actual vertex bounds with the head turned and the mast raised."""
    head = next(obj for obj in root.children_recursive if obj.name == meta["head"])
    support = next(obj for obj in root.children_recursive if obj.name == meta["support"])
    rest = head.matrix_local.copy()
    support_rest = support.matrix_world.copy()
    result = {"rest": _bounds(root)}
    poses = {"yaw90": rest @ Matrix.Rotation(math.pi / 2, 4, "Z")}
    if meta["mode"] == "mast":
        raised = rest.copy()
        raised.translation.z += 1
        poses["raised1m"] = raised
    try:
        for label, matrix in poses.items():
            head.matrix_local = matrix
            bpy.context.view_layer.update()
            _near(support.matrix_world, support_rest, f"{root.name} support moved in {label}")
            result[label] = _bounds(root)
    finally:
        head.matrix_local = rest
        bpy.context.view_layer.update()
    return result


def check_pose_reduction(original, reduced, extent):
    errors = {}
    for pose, bounds in original.items():
        error = max(abs(a - b) for key in ("min", "max") for a, b in zip(bounds[key], reduced[pose][key]))
        if error > max(.025, extent * .015):
            raise ValueError(f"Equipment silhouette drift in {pose}: {error} m")
        errors[pose] = error
    return errors

"""Add visual yaw pivots to the retained exterior parts before runtime batching.

This only reparents original surfaces. It represents the game's existing aiming
and radar-scan presentation, not surveyed joint limits or internal mechanisms.
Call on an unsaved copy of an authoring scene; never write over the source .blend.
Source coordinates are metres, +Z up and -Y forward. glTF export maps yaw to +Y.
"""

import math

import bpy
from mathutils import Matrix, Vector


# Explicit authored part names prevent hull, wheel and unrelated mast surfaces
# from following the weapon. Blender's numeric duplicate suffixes remain valid.
HEADS = {
    "gun_skyranger": ((0, .80, 2.398), (
        "Closed turret lower collar", "Continuous faceted turret exterior",
        "Front radar-panel closed backing", "Closed front radar-panel face",
        "Turret shell visible fastening", "Turret side closed ventilation recess",
        "Vent shallow cover bar", "Closed central gun-well shadow",
        "Rear radar-panel perimeter", "Closed rear radar-panel face",
        "Long tapered angular barrel shroud", "Capped muzzle exterior",
        "Closed dark muzzle face", "Covered exterior shroud attachment",
        "Optical-head", "Faceted optical-head", "Optical window dark gasket",
        "Sealed flat optical glass", "Short aerial base", "Short closed aerial exterior",
    )),
    "gun_gepard": ((0, -.30, 1.73), (
        "Turret closed base ring", "Gepard faceted turret", "Front tracking radome collar",
        "Closed tracking radome", "Optical upper housing", "Roof optical face",
        "Closed roof hatch", "Hatch handle", "Cosmetic aerial", "Turret handrail",
        "External gun cradle cover", "Gepard outer side equipment cover",
        "Cosmetic closed barrel exterior", "External barrel jacket",
        "Closed muzzle exterior", "Opaque muzzle cap", "Muzzle side recess illustration",
        "Closed search radar support", "Rounded search radar housing", "Search radar dark face",
    )),
    "missile_hvm": ((0, .90, 1.78), (
        "Stormer static turret base", "Stormer central turret pedestal",
        "Stormer sealed exterior canister", "Stormer canister external band",
        "Stormer closed front cap", "Stormer front cap face", "Stormer closed rear cap",
        "Stormer bank side shield", "Stormer canister bank crossrail",
        "Stormer plain closed bank support", "Stormer central closed sight housing",
        "Stormer opaque sight bezel", "Stormer sight front glass",
        "Stormer upper sensor stalk", "Stormer upper closed sensor", "Stormer upper sensor face",
    )),
    "missile_rr": ((0, .10, 2.335), (
        "Mounting ring seam", "Broad visible U cradle", "Closed central head pedestal",
        "Faceted fixed sensor housing", "Sensor face panel", "Optic sealed bezel",
        "Flat decorative optic", "Closed rectangular sensor cover", "Closed housing side cap",
        "Cradle upper corner enclosure", "Canister carrier beam", "External closed side mount",
        "Sealed cosmetic canister", "Canister exterior band", "Closed front protective cap",
        "Shallow cap moulding", "Canister rear closure", "External support saddle",
        "Small exterior caution plate", "Visible cover fixing", "Short external loom silhouette",
    )),
    "gun_s": ((0, 1.63, 1.87), (
        "Pedestal top collar", "Fixed visual cradle", "Closed cradle cheek",
        "Fixed L7A2 exterior", "L7A2 closed equipment box", "L7A2 box support silhouette",
    )),
    "gun_50": ((0, 1.63, 2.01), (
        "Pedestal top collar", "Fixed visual cradle", "Closed cradle cheek",
        "Fixed L111A1 exterior", "L111A1 closed equipment box", "L111A1 box support silhouette",
    )),
    "gun_hmg": ((0, 1.55, 1.42), ("Fixed generic 12.7 mm station",)),
    "missile": ((0, .49, 1.90), (
        "Coyote fixed display pack", "Coyote fixed closed side support",
        "Coyote closed lower pack backing",
    )),
    "missile_l": ((0, .25, .91), (
        "NASAMS static plinth top", "NASAMS closed pedestal silhouette",
        "NASAMS fixed exterior side support", "NASAMS closed rack bearing cover",
        "NASAMS fixed photographed display posture",
    )),
    "gun_l": ((0, 0, .49), (
        "Mk3 continuous faceted twin-cheek enclosure", "Mk3 closed central saddle",
        "Mk3 closed side ventilation slit", "Mk3 sloping cheek access cover",
        "Mk3 upper edge grab rail", "Mk3 rail foot", "Mk3 upper seam fastener",
        "Mk3 lower front vent", "Mk3 sloping rear inspection cover",
        "Mk3 closed tapered barrel shroud", "Mk3 shroud underside cosmetic rib",
        "Mk3 solid outer muzzle shaft", "Mk3 closed external muzzle collar",
        "Mk3 opaque muzzle end", "Mk3 fixed sensor plinth", "Mk3 sensor neck",
        "Mk3 closed sensor rear enclosure", "Mk3 circular radar rear housing",
        "Mk3 flat circular radar face", "Mk3 optical sensor closed housing",
        "Mk3 large optical window", "Mk3 lower optical window", "Mk3 small optical window",
    )),
    "missile_paladin": ((0, -1.80, 1.0), (
        "Paladin fixed pedestal", "Paladin closed faceted side enclosure",
        "Paladin fixed outer cheek", "Paladin static cheek cap", "Paladin cheek cap cosmetic bolt",
        "Paladin sealed rear equipment fairing", "Paladin closed tapered upper fairing",
        "Paladin solid barrel exterior", "Paladin closed outer muzzle collar",
        "Paladin opaque muzzle end",
    )),
    "laser_s": ((0, 1.22, 2.55), (
        "Large covered LOCUST exterior housing", "Director front central dark recess",
        "Large closed upper protective face", "Small closed lower protective face",
        "Director front cover frame", "Director side ventilation shadow",
        "Director exterior side fixing", "Visible front cross brace", "Closed centre front cover",
    )),
    "laser_rfdew": ((0, 2.03, 3.59), (
        "Fixed upper equipment support", "Opaque upper panel backing", "Upper frame side rail",
        "Upper exterior cross rail", "Shallow opaque outer-face rib", "Shallow outer face cross rib",
        "Closed upper accessory camera", "Opaque accessory camera face", "Upper plain safety label",
    )),
}

SPINS = {
    "gun_gepard": ((0, .89, 3.63), ("Rounded search radar housing", "Search radar dark face")),
    "radar_giraffe": ((0, 1.63, 2.43), (
        "Giraffe 1X closed faceted radar head", "Radar head rear panel seal",
        "Radar head closed rear panel", "Radar shroud moulded side edge",
        "Upper shroud closed fastening pad", "Upper shroud external fastener",
    )),
}

FIXED = {
    "missile_skysabre": "Vertical-launch rack stays fixed to the carrier.",
    "jammer_jupiter": "Omnidirectional aerials and closed enclosure stay fixed to the rack.",
    "jammer_sf": "Photographed portable enclosure stays fixed to its representative rack.",
    "interceptor_s": "Parked F700 and trailer stay fixed; only the in-flight drone spins its rotors.",
    "interceptor_l": "Photographed fixed launch support and parked aircraft stay fixed to the carrier.",
}


# A visual origin on a named exterior surface, or the parked airframe's centre.
# Tuple: kind, authored part prefix, local bounding-box axis (None = centre),
# endpoint sign, choose highest matching object instead of the first duplicate.
# These are cosmetic points only; no range, trajectory or physics uses them.
EMITTERS = {
    "gun_skyranger": ("gun", "Closed dark muzzle face", 2, 1, False),
    "gun_gepard": ("gun", "Opaque muzzle cap", 2, 1, False),
    "gun_s": ("gun", "L7A2 solid muzzle silhouette", 2, 1, False),
    "gun_50": ("gun", "L111A1 closed muzzle cap", 2, 1, False),
    "gun_hmg": ("gun", "L111A1 closed muzzle cap", 2, 1, False),
    "gun_l": ("gun", "Mk3 opaque muzzle end", 2, 1, False),
    "missile_paladin": ("gun", "Paladin opaque muzzle end", 2, 1, False),
    "missile": ("launch", "Coyote closed cell 0-0 sealed cap face", 1, -1, False),
    "missile_l": ("launch", "NASAMS closed cell 0-0 sealed cap face", 1, -1, False),
    "missile_hvm": ("launch", "Stormer front cap face", 2, -1, False),
    "missile_rr": ("launch", "Closed front protective cap", 2, -1, False),
    "missile_skysabre": ("launch", "Sealed external canister 1-1 closed end cap", 2, 1, True),
    "interceptor_s": ("launch", "White angular F700 cover", None, 0, False),
    "interceptor_l": ("launch", "AS3 rounded wide closed fuselage", None, 0, False),
    "laser_s": ("beam", "Large closed upper protective face", 2, 1, False),
    "laser_rfdew": ("beam", "Opaque upper panel backing", 1, 1, False),
}


def _emitter(asset_id, root, head):
    """Derive a point from source geometry, then express it in its GLB frame."""
    kind, prefix, axis, sign, highest = EMITTERS[asset_id]
    matches = sorted((obj for obj in root.children_recursive
                      if obj.type == "MESH" and obj.name.startswith(prefix)), key=lambda obj: obj.name)
    if not matches:
        raise ValueError(f"{asset_id}: missing visual emitter surface {prefix}")
    surface = max(matches, key=lambda obj: obj.matrix_world.translation.z) if highest else matches[0]
    low = Vector(tuple(min(c[i] for c in surface.bound_box) for i in range(3)))
    high = Vector(tuple(max(c[i] for c in surface.bound_box) for i in range(3)))
    point = (low + high) / 2
    if axis is not None:
        point[axis] = high[axis] if sign > 0 else low[axis]
    world_point = surface.matrix_world @ point
    reference = head if head != root else root
    local = reference.matrix_world.inverted() @ world_point
    exported = [local.x, local.z, -local.y]
    if not all(math.isfinite(value) for value in exported):
        raise ValueError(f"{asset_id}: non-finite visual emitter point")
    return {"node": head.name if head != root else None, "position": exported, "kind": kind}


def _ancestor_selected(obj, selected):
    parent = obj.parent
    while parent:
        if parent in selected:
            return True
        parent = parent.parent
    return False


def _pivot(root, parent, name, location, prefixes):
    """Select by explicit part names and reparent only the highest selected nodes."""
    children = list(root.children_recursive)
    missing = [prefix for prefix in prefixes if not any(obj.name.startswith(prefix) for obj in children)]
    if missing:
        raise ValueError(f"{root.name}: missing authored parts for {name}: {missing}")
    selected = {obj for obj in children if obj.name.startswith(prefixes)}
    if not selected:
        raise ValueError(f"{root.name}: no authored surfaces for {name}")
    top = [obj for obj in selected if not _ancestor_selected(obj, selected)]
    if not any(obj.type == "MESH" or any(c.type == "MESH" for c in obj.children_recursive)
               for obj in top):
        raise ValueError(f"{root.name}: {name} would have no visible surfaces")
    original = {obj: obj.matrix_world.copy() for obj in top}
    pivot = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent = parent
    pivot.matrix_world = root.matrix_world @ Matrix.Translation(location)
    pivot["axis"] = "y"  # exported glTF axis; Blender's source axis is +Z
    pivot["presentation_only"] = True
    bpy.context.view_layer.update()
    for obj, matrix in original.items():
        obj.parent = pivot
        obj.matrix_world = matrix
    bpy.context.view_layer.update()
    return pivot


def articulate(asset_id, root):
    """Return runtime articulation metadata, without changing the rest pose.

    All added nodes have identity rotations/scales. Consumers set head.rotation.y
    to world aim minus hull heading plus yawOffset, and animate spin separately.
    There is no truthful mast-extension rig in these sources, so raise stays null.
    """
    if asset_id not in HEADS and asset_id not in SPINS and asset_id not in FIXED:
        return {}
    if any(obj.name.startswith("equipment_") for obj in root.children_recursive):
        raise ValueError("Runtime articulation was already applied")
    bpy.context.view_layer.update()
    before = {obj: obj.matrix_world.copy() for obj in root.children_recursive}
    meta = {"head": None, "spin": None, "raise": None, "yawOffset": 0}
    head = root
    if asset_id in HEADS:
        position, names = HEADS[asset_id]
        head = _pivot(root, root, "equipment_head", position, names)
        meta["head"] = head.name
    if asset_id in SPINS:
        position, names = SPINS[asset_id]
        spin = _pivot(root, head, "equipment_spin", position, names)
        meta["spin"] = spin.name
    if asset_id == "laser_rfdew":
        meta["yawOffset"] = math.pi  # the photographed panel faces the vehicle rear
    if asset_id in FIXED:
        meta["fixedReason"] = FIXED[asset_id]
    if asset_id in EMITTERS:
        meta["emitter"] = _emitter(asset_id, root, head)
    for obj, matrix in before.items():
        error = max(abs(a - b) for row_a, row_b in zip(matrix, obj.matrix_world)
                    for a, b in zip(row_a, row_b))
        if error > 2e-5:
            raise ValueError(f"{asset_id}: reparenting moved {obj.name} by {error}")
    return meta

"""Deterministic, original surface textures for photographed drone exteriors."""

from pathlib import Path

import bpy
import numpy as np

from apache_materials import texture
from equipment_catalogue_remaining import REMAINING_PALETTES
from equipment_catalogue_observation import OBSERVATION_PALETTES
from equipment_catalogue_radio import RADIO_PALETTES
from equipment_catalogue_jamming import JAMMING_PALETTES


PALETTES = {
    "orlan10": ((.40, .45, .47), .59, 10),
    "shahed136": ((.62, .60, .53), .59, 136),
    "geran2": ((.055, .060, .064), .68, 202),
    "geran3": ((.055, .060, .064), .68, 203),
    "lancet3": ((.60, .64, .66), .61, 303),
    "molniya2": ((.42, .45, .44), .74, 402),
    "kvn": ((.62, .55, .04), .72, 486),
    "gerbera": ((.72, .75, .74), .80, 329),
    "ch901": ((.75, .76, .73), .62, 901),
    "feilong300d": ((.48, .51, .50), .63, 300),
    "sunflower200": ((.64, .63, .58), .65, 200),
    "asn209": ((.52, .025, .03), .52, 209),
    "skywalker": ((.78, .80, .78), .61, 601),
    "asn301": ((.64, .67, .68), .62, 301),
    "wingloong2": ((.47, .51, .55), .58, 602),
    "mavic3": ((.33, .35, .36), .56, 703),
    "mavic3t": ((.29, .31, .32), .60, 704),
    "mavic3pro": ((.34, .36, .37), .56, 705),
    "mini4pro": ((.60, .61, .59), .60, 706),
    "matrice30t": ((.24, .27, .28), .61, 730),
    "matrice300": ((.16, .18, .19), .62, 731),
    "agrast30": ((.70, .72, .71), .60, 732),
    "evomax4t": ((.34, .37, .39), .58, 804),
    "evo2t": ((.40, .42, .43), .58, 802),
    "fpv7inch": ((.045, .055, .065), .65, 907),
    "fpv10inch": ((.045, .055, .065), .65, 910),
    "fpv13inch": ((.025, .12, .42), .62, 913),
    "fpvlastmile": ((.045, .055, .065), .65, 914),
    "shahed131": ((.035, .045, .052), .48, 131),
    "mohajer6": ((.68, .68, .62), .60, 1006),
    "ababil2": ((.76, .77, .73), .62, 1002),
    "hilux": ((.16, .19, .115), .48, 2001),
    "patria": ((.12, .16, .085), .66, 2002),
    "mule": ((.22, .26, .16), .72, 2003),
    "gun_skyranger": ((.12, .16, .095), .72, 2101),
    "gun_gepard": ((.12, .16, .085), .70, 2102),
    "missile_hvm": ((.10, .13, .075), .68, 2103),
    "missile_skysabre": ((.14, .18, .10), .69, 2104),
    "missile_rr": ((.14, .18, .10), .68, 2201),
    "laser_s": ((.48, .40, .28), .68, 2202),
    "laser_rfdew": ((.14, .18, .10), .69, 2203),
    "interceptor_l": ((.16, .19, .115), .48, 2204),
    "radar_giraffe": ((.035, .044, .039), .52, 2205),
    "jammer_jupiter": ((.16, .19, .115), .48, 2206),
    "jammer_sf": ((.16, .19, .115), .48, 2207),
    "gun_s": ((.16, .19, .115), .48, 2208),
    "gun_50": ((.16, .19, .115), .48, 2209),
    "gun_hmg": ((.16, .19, .115), .48, 2210),
    "interceptor_s": ((.70, .72, .72), .68, 2211),
    "missile": ((.40, .31, .19), .69, 2212),
    "missile_l": ((.085, .115, .075), .69, 2213),
    "missile_paladin": ((.09, .16, .08), .72, 2214),
    "gun_l": ((.16, .19, .13), .72, 2215),
    "boxer": ((.12, .16, .095), .72, 2301),
    "mansv": ((.14, .18, .10), .69, 2302),
    "landrover": ((.15, .18, .10), .66, 2303),
    "jackal": ((.44, .35, .22), .68, 2304),
    "foxhound": ((.43, .34, .20), .72, 2305),
    "van": ((.78, .80, .79), .55, 2306),
    "lorry": ((.73, .75, .74), .49, 2307),
    "camm": ((0.68, 0.7, 0.68), .58, 2501),
    "amraam": ((0.49, 0.52, 0.51), .58, 2502),
    "starstreak": ((0.64, 0.65, 0.61), .58, 2503),
    "lmm": ((0.55, 0.57, 0.54), .58, 2504),
    "coyote2": ((0.035, 0.04, 0.042), .58, 2505),
    "frankenburg_mk1": ((0.1, 0.11, 0.105), .58, 2506),
    "sting": ((0.022, 0.028, 0.024), .58, 2507),
    "p1sun": ((0.05, 0.052, 0.05), .58, 2508),
    "dronehunter": ((0.68, 0.66, 0.55), .58, 2509),
    "merops": ((0.65, 0.68, 0.67), .58, 2510),
    "dauphin": ((.018, .032, .075), .49, 2401),
    "chinook": ((.12, .15, .09), .68, 2402),
    "merlin": ((.30, .34, .35), .62, 2403),
    "a400m": ((.31, .36, .38), .61, 2404),
    "typhoon": ((.52, .56, .57), .57, 2405),
    "boeing747": ((.80, .82, .81), .48, 2406),
}


PALETTES.update(REMAINING_PALETTES)
PALETTES.update(OBSERVATION_PALETTES)
PALETTES.update(RADIO_PALETTES)
PALETTES.update(JAMMING_PALETTES)


def make_materials(directory, variant):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    base, rough_base, seed = PALETTES[variant]
    rng = np.random.default_rng(seed)
    size = 1024
    y, x = np.mgrid[0:size, 0:size]
    fine = rng.normal(0, 1, (size, size))
    mottling = (np.sin(x * .019) * np.cos(y * .023) + np.sin((x + y) * .013)) * .004
    grain = fine * .0015 + mottling
    rgb = np.stack([value + grain for value in base], axis=-1)
    # Subtle moulded-composite variation, not exaggerated rust or metal scratches.
    colour = texture(f"{variant}-skin-colour", np.clip(rgb, 0, 1), directory)
    rough = np.clip(rough_base + fine * .015 + mottling * 3, .48, .90)
    roughness = texture(f"{variant}-skin-roughness", np.repeat(rough[:, :, None], 3, axis=2), directory, False)
    normal = np.stack([.5 + fine * .009, .5 + np.roll(fine, 1, 0) * .009, np.ones_like(fine)], axis=-1)
    normals = texture(f"{variant}-skin-normal", np.clip(normal, 0, 1), directory, False)
    specs = {
        "paint": (base, rough_base, 0),
        "panel": (tuple(v * .91 for v in base), min(.9, rough_base + .05), 0),
        "seam": (tuple(v * .37 for v in base), .8, 0),
        "rubber": ((.014, .017, .019), .84, 0),
        "metal": ((.17, .18, .18), .42, .72),
        "dark": ((.022, .025, .028), .6, .05),
        "glass": ((.025, .045, .055), .16, .25),
        "lens": ((.04, .075, .11), .09, .45),
        "stencil": ((.07, .075, .07), .8, 0),
        "warning": ((.42, .30, .09), .7, 0),
        "marking_red": ((.45, .025, .018), .67, 0),
        "foam": ((.77, .78, .73), .86, 0),
        "wood": ((.34, .24, .13), .76, 0),
        "carbon": ((.025, .030, .032), .64, .03),
    }
    materials = {}
    for name, (colour_value, rough_value, metallic) in specs.items():
        material = bpy.data.materials.new(f"{variant}_{name}")
        material.use_nodes = True
        material.diffuse_color = (*colour_value, 1)
        shader = material.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = (*colour_value, 1)
        shader.inputs["Roughness"].default_value = rough_value
        shader.inputs["Metallic"].default_value = metallic
        if name == "paint":
            for image, socket in [(colour, "Base Color"), (roughness, "Roughness")]:
                node = material.node_tree.nodes.new("ShaderNodeTexImage")
                node.image = image
                material.node_tree.links.new(node.outputs["Color"], shader.inputs[socket])
        if name in {"paint", "panel"}:
            node = material.node_tree.nodes.new("ShaderNodeTexImage")
            node.image = normals
            normal_map = material.node_tree.nodes.new("ShaderNodeNormalMap")
            normal_map.inputs["Strength"].default_value = .12
            material.node_tree.links.new(node.outputs["Color"], normal_map.inputs["Color"])
            material.node_tree.links.new(normal_map.outputs["Normal"], shader.inputs["Normal"])
        materials[name] = material
    return materials

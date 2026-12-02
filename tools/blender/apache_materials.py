"""Original, deterministic paint textures and export-compatible glTF materials."""

from pathlib import Path

import bpy
import numpy as np


def texture(name, rgb, directory, colour=True):
    size = rgb.shape[0]
    image = bpy.data.images.new(name, width=size, height=size, alpha=False)
    if not colour:
        image.colorspace_settings.name = "Non-Color"
    pixels = np.ones((size, size, 4), dtype=np.float32)
    pixels[:, :, :3] = rgb
    image.pixels.foreach_set(pixels.ravel())
    image.filepath_raw = str(directory / f"{name}.png")
    image.file_format = "PNG"
    image.save()
    image.pack()
    return image


def make_materials(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(64064)
    size = 1024
    y, x = np.mgrid[0:size, 0:size]
    fine = rng.normal(0, 1, (size, size))
    weather = (np.sin(x * .021) * np.cos(y * .017) + np.sin((x + y) * .058)) * .002
    grain = fine * .003 + weather
    rgb = np.stack([.068 + grain, .078 + grain, .056 + grain], axis=-1)
    # Restrained scuff marks, without baking lighting into the paint colour.
    for _ in range(260):
        px, py = rng.integers(0, size - 35, 2)
        length = int(rng.integers(2, 28))
        rgb[py:py + 1, px:px + length] += rng.uniform(.008, .03)
    colour = texture("apache-paint-colour", np.clip(rgb, .01, .3), directory)
    rough = np.clip(.7 + fine * .025 + weather * 5, .48, .87)
    roughness = texture("apache-paint-roughness", np.repeat(rough[:, :, None], 3, axis=2), directory, False)
    normal = np.stack([.5 + fine * .018, .5 + np.roll(fine, 1, 0) * .018, np.ones_like(fine)], axis=-1)
    normals = texture("apache-paint-normal", np.clip(normal, 0, 1), directory, False)
    specs = {
        "paint": ((.068, .078, .056), .78, .08),
        "panel": ((.056, .064, .046), .78, .08),
        "edge": ((.082, .090, .068), .66, .22),
        "metal": ((.10, .11, .105), .46, .7),
        "dark": ((.013, .017, .018), .53, .35),
        "rubber": ((.012, .014, .015), .9, 0),
        "glass": ((.025, .044, .052), .13, .35),
        "lens": ((.08, .13, .21), .08, .65),
        "warning": ((.42, .31, .07), .72, .05),
        "stencil": ((.34, .36, .26), .8, 0),
        "red": ((.28, .015, .008), .22, .25),
        "green": ((.007, .24, .09), .22, .25),
    }
    materials = {}
    for name, (base, rough, metallic) in specs.items():
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*base, 1)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metallic
        if name == "paint":
            for image, socket in [(colour, "Base Color"), (roughness, "Roughness")]:
                node = mat.node_tree.nodes.new("ShaderNodeTexImage")
                node.image = image
                mat.node_tree.links.new(node.outputs["Color"], bsdf.inputs[socket])
        if name in {"paint", "panel"}:
            node = mat.node_tree.nodes.new("ShaderNodeTexImage")
            node.image = normals
            bump = mat.node_tree.nodes.new("ShaderNodeNormalMap")
            bump.inputs["Strength"].default_value = .18
            mat.node_tree.links.new(node.outputs["Color"], bump.inputs["Color"])
            mat.node_tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        if name == "glass":
            # Tinted partial opacity keeps the two seats visible without transmission render passes.
            bsdf.inputs["Alpha"].default_value = .88
            mat.surface_render_method = "DITHERED"
            mat.diffuse_color = (*base, .88)
        if name in {"red", "green"}:
            bsdf.inputs["Emission Color"].default_value = (*base, 1)
            bsdf.inputs["Emission Strength"].default_value = .7
        materials[name] = mat
    return materials

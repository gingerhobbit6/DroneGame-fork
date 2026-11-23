"""Original cosmetic tracks, surface paint and faceted exterior forms."""
import math
from pathlib import Path

import numpy as np

from apache_materials import texture
from apache_primitives import cylinder, mesh


def camouflage(materials):
    """Original colour patches, independent of the reference photographs."""
    size = 1024
    y, x = np.mgrid[0:size, 0:size] * math.tau / size
    first = np.sin(x * 2 + np.cos(y * 3) * .7) + np.cos(y * 2 - x) * .65
    second = np.cos(x * 3 - .8) + np.sin(y * 3 + np.sin(x) * .8) * .6
    rng = np.random.default_rng(2102)
    base = np.empty((size, size, 3))
    base[:] = (.12, .16, .085)
    base[first > .65] = (.105, .066, .04)
    base[(second > .95) & (first < .7)] = (.025, .031, .023)
    base += rng.normal(0, .0015, (size, size, 1))
    directory = Path(__file__).resolve().parents[2] / "art/gun_gepard/textures"
    image = texture("gepard-original-camouflage", np.clip(base, 0, 1), directory)
    for key in ("paint", "panel"):
        mat = materials[key]
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = image
        mat.node_tree.links.new(node.outputs["Color"],
                                mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


def polygon_prism(name, outline, lower, upper, material, root, taper=1):
    count = len(outline)
    vertices = [(x, y, lower) for x, y in outline]
    vertices += [(x * taper, y * taper, upper) for x, y in outline]
    faces = [tuple(reversed(range(count))), tuple(range(count, 2 * count))]
    faces += [(i, (i + 1) % count, (i + 1) % count + count, i + count)
              for i in range(count)]
    return mesh(name, vertices, faces, material, bevel=.025, parent=root)


def side_prism(name, outline, half_width, material, root):
    area = sum(y * zz - yy * z for (y, z), (yy, zz)
               in zip(outline, outline[1:] + outline[:1]))
    if area < 0:
        outline = list(reversed(outline))
    count = len(outline)
    vertices = [(x, y, z) for x in (-half_width, half_width) for y, z in outline]
    faces = [tuple(reversed(range(count))), tuple(range(count, 2 * count))]
    faces += [(i, (i + 1) % count, (i + 1) % count + count, i + count)
              for i in range(count)]
    return mesh(name, vertices, faces, material, bevel=.025, parent=root)


def rounded_panel(name, centre, size, radius, material, root):
    """Closed rounded rectangle with straight edges, as in the KNDS radar photo."""
    width, depth, height = size
    outline = []
    for cx, cz, start in ((width / 2 - radius, height / 2 - radius, 0),
                          (-width / 2 + radius, height / 2 - radius, 90),
                          (-width / 2 + radius, -height / 2 + radius, 180),
                          (width / 2 - radius, -height / 2 + radius, 270)):
        for step in range(7):
            angle = math.radians(start + step * 15)
            outline.append((cx + radius * math.cos(angle), cz + radius * math.sin(angle)))
    count = len(outline)
    vertices = [(x, y, z) for y in (-depth / 2, depth / 2) for x, z in outline]
    faces = [tuple(range(count)), tuple(reversed(range(count, count * 2)))]
    faces += [(i, i + count, (i + 1) % count + count, (i + 1) % count) for i in range(count)]
    obj = mesh(name, vertices, faces, material, bevel=.012, parent=root)
    obj.location = centre
    return obj


def _track_path(t):
    # A closed visual belt, not a suspension or drive mechanism.
    if t < 1:
        return -2.8 + 5.6 * t, 1.24, 1, 0
    if t < 2:
        angle = math.pi / 2 - (t - 1) * math.pi
        return 2.8 + .59 * math.cos(angle), .65 + .59 * math.sin(angle), math.sin(angle), -math.cos(angle)
    if t < 3:
        return 2.8 - 5.6 * (t - 2), .06, -1, 0
    angle = -math.pi / 2 - (t - 3) * math.pi
    return -2.8 + .59 * math.cos(angle), .65 + .59 * math.sin(angle), math.sin(angle), -math.cos(angle)


def _tread_blocks(name, blocks, size, material, root, bevel):
    """Editable disconnected blocks in one mesh avoid hundreds of operator calls."""
    corners = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
               (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
    cube_faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
                  (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    vertices, faces = [], []
    for x, y, z, angle in blocks:
        start = len(vertices)
        c, s = math.cos(angle), math.sin(angle)
        for xx, yy, zz in corners:
            xx, yy, zz = xx * size[0] / 2, yy * size[1] / 2, zz * size[2] / 2
            vertices.append((x + xx, y + c * yy - s * zz, z + s * yy + c * zz))
        faces += [tuple(start + i for i in face) for face in cube_faces]
    mesh(name, vertices, faces, material, bevel=bevel, parent=root)


def tracks(materials, root):
    for side in (-1, 1):
        x = side * 1.43
        count = 128
        vertices = []
        for index in range(count):
            y, z, dy, dz = _track_path(index * 4 / count)
            for xx, radial in ((x - .245, -.025), (x + .245, -.025),
                               (x - .245, .025), (x + .245, .025)):
                vertices.append((xx, y - dz * radial, z + dy * radial))
        faces = []
        for index in range(count):
            a, b = index * 4, ((index + 1) % count) * 4
            faces += [(a, b, b + 1, a + 1), (a + 2, a + 3, b + 3, b + 2),
                      (a, a + 2, b + 2, b), (a + 1, b + 1, b + 3, a + 3)]
        mesh("Gepard closed cosmetic track belt", vertices, faces, materials["dark"], parent=root)
        samples = [i / 38 for i in range(38)] + [1 + i / 14 for i in range(14)]
        samples += [2 + i / 38 for i in range(38)] + [3 + i / 14 for i in range(14)]
        shoes, pads = [], []
        for t in samples:
            y, z, dy, dz = _track_path(t)
            shoes.append((x, y - dz * .024, z + dy * .024, math.atan2(dz, dy)))
            pads.append((x, y - dz * .054, z + dy * .054, math.atan2(dz, dy)))
        _tread_blocks("Gepard exterior tread shoes", shoes, (.51, .122, .055),
                      materials["metal"], root, .006)
        _tread_blocks("Gepard rubber tread faces", pads, (.35, .105, .016),
                      materials["rubber"], root, .004)
        # Seven road wheels, with small return rollers and raised end wheels.
        for y in (-2.16, -1.44, -.72, 0, .72, 1.44, 2.16):
            for radius, outward, depth, mat in ((.345, .0, .25, "rubber"),
                                               (.295, .248, .02, "panel"),
                                               (.09, .267, .025, "paint")):
                start = (x + side * outward, y, .43)
                end = (x + side * (outward + depth), y, .43)
                cylinder("Gepard road wheel exterior", start, end, radius,
                         materials[mat], vertices=36, parent=root)
        for y in (-2.9, 2.9):
            cylinder("Gepard raised end wheel", (x, y, .76),
                     (x + side * .22, y, .76), .42, materials["panel"],
                     vertices=32, parent=root)
            for index in range(8):
                angle = index * math.tau / 8
                yy, zz = y + .29 * math.cos(angle), .76 + .29 * math.sin(angle)
                cylinder("End wheel dark recess illustration", (x + side * .225, yy, zz),
                         (x + side * .23, yy, zz), .066, materials["dark"], vertices=12, parent=root)
        for y in (-2.0, -.7, .7, 2.0):
            cylinder("Upper return roller", (x, y, 1.09), (x + side * .15, y, 1.09),
                     .12, materials["rubber"], vertices=20, parent=root)

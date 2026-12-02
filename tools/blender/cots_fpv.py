"""Original category illustrations for 7-, 10- and 13-inch hobby-style FPV quads.

Photographic references: iFlight Chimera7 Pro V2 and BlueBird Zhakh 10/13
storefront images. These are generic visual categories, not product replicas.
The last-mile variant adds an illustrative closed camera housing, without
representing any manufacturer's module. No payload, wiring or internals.
Blender metres, nose -Y, Z up. Propellers rotate about local Z.
"""

import math

import bpy
import numpy as np

from apache_primitives import box, cylinder, mesh, sphere


def _carbon_surface(material):
    """Pack an original, low-contrast twill image that also exports to glTF."""
    size = 256
    y, x = np.mgrid[0:size, 0:size]
    over = ((x // 4 + y // 4) % 4) < 2
    fibre = np.where(over, np.cos(x * math.pi / 2), np.cos(y * math.pi / 2))
    shade = .18 + over * .028 + fibre * .012
    rgba = np.stack([shade * .92, shade * .97, shade, np.ones_like(shade)], axis=-1)
    image = bpy.data.images.new(material.name + " original twill", width=size, height=size)
    image.pixels.foreach_set(rgba.astype(np.float32).ravel())
    image.pack()
    nodes, links = material.node_tree.nodes, material.node_tree.links
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = image
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (12, 12, 1)
    coordinates = nodes.new("ShaderNodeTexCoord")
    links.new(coordinates.outputs["UV"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], texture.inputs["Vector"])
    links.new(texture.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])


def _plate(name, outline, z, depth, material, root):
    count = len(outline)
    vertices = [(x, y, z - depth / 2) for x, y in outline]
    vertices += [(x, y, z + depth / 2) for x, y in outline]
    faces = [tuple(reversed(range(count))), tuple(range(count, 2 * count))]
    faces += [(i, (i + 1) % count, (i + 1) % count + count, i + count)
              for i in range(count)]
    return mesh(name, vertices, faces, material, bevel=.0007, parent=root)


def _beam(name, start, end, width, z, depth, material, root):
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = math.hypot(dx, dy)
    nx, ny = -dy * width / (2 * length), dx * width / (2 * length)
    outline = [(start[0] + nx, start[1] + ny), (end[0] + nx, end[1] + ny),
               (end[0] - nx, end[1] - ny), (start[0] - nx, start[1] - ny)]
    return _plate(name, outline, z, depth, material, root)


def _frame(mats, root, scale, motors, braced):
    lower = [(-.023, -.103), (.023, -.103), (.031, -.081), (.027, -.041),
             (.023, .092), (.014, .112), (-.014, .112), (-.023, .092),
             (-.027, -.041), (-.031, -.081)]
    _plate("FPV lower carbon plate", [(x * scale, y * scale) for x, y in lower],
           .65, .004, mats["carbon"], root)
    _plate("FPV upper carbon plate", [(x * scale * .82, y * scale) for x, y in lower],
           .65 + .034 * scale, .003, mats["carbon"], root)
    # This closed shadow cover deliberately has no electronics or wiring inside it.
    box("FPV closed centre cover", (0, .018 * scale, .65 + .016 * scale),
        (.041 * scale, .092 * scale, .024 * scale), mats["dark"],
        bevel=.003, parent=root)
    for x in (-.018, .018):
        for y in (-.081, .061):
            cylinder("FPV side standoff", (x * scale, y * scale, .652),
                     (x * scale, y * scale, .65 + .034 * scale),
                     .0025 * scale, mats["metal"], vertices=12, parent=root)
            cylinder("FPV top fastener", (x * scale, y * scale, .6513 + .034 * scale),
                     (x * scale, y * scale, .6525 + .034 * scale),
                     .0035 * scale, mats["dark"], vertices=12, parent=root)
    for _, x, y, _ in motors:
        _beam("FPV flat carbon arm", (math.copysign(.017 * scale, x), y * .25),
              (x, y), .014 * scale, .65, .005 * scale, mats["carbon"], root)
        if scale < 1.1:
            box("FPV muted red motor bumper", (x, y, .644), (.028, .031, .009),
                mats["marking_red"], bevel=.004, parent=root)
    if braced:
        for first, second in ((0, 1), (2, 3), (0, 2), (1, 3)):
            a, b = motors[first], motors[second]
            _beam("FPV outer carbon brace", (a[1] * .92, a[2] * .92),
                  (b[1] * .92, b[2] * .92), .007, .646, .003,
                  mats["carbon"], root)


def _camera(mats, root, scale, sensor):
    y, z = -.092 * scale, .65 + .015 * scale
    box("FPV closed camera body", (0, y, z), (.027 * scale, .026 * scale, .026 * scale),
        mats["dark"], bevel=.003, parent=root)
    cylinder("FPV camera surround", (0, y - .0135 * scale, z),
             (0, y - .017 * scale, z), .0105 * scale, mats["rubber"],
             vertices=32, parent=root)
    cylinder("FPV lens", (0, y - .0172 * scale, z), (0, y - .018 * scale, z),
             .0075 * scale, mats["lens"], vertices=32, parent=root)
    for side in (-1, 1):
        box("FPV camera cheek", (side * .017 * scale, y, z),
            (.004, .032 * scale, .033 * scale), mats["carbon"],
            bevel=.002, parent=root)
    if sensor:
        box("Illustrative sensor mounting pad", (0, -.077, .6895),
            (.026, .021, .010), mats["rubber"], bevel=.001, parent=root)
        box("Illustrative secondary sensor housing", (0, -.077, .708),
            (.039, .029, .029), mats["panel"], bevel=.004, parent=root)
        cylinder("Illustrative secondary sensor window", (0, -.092, .708),
                 (0, -.094, .708), .010, mats["glass"], vertices=32, parent=root)


def _pack_and_aerial(mats, root, scale, twin):
    z = .65 + .066 * scale
    plate_top, pack_bottom = .6515 + .034 * scale, z - .0285 * scale
    box("FPV plain pack backing pad", (0, .018 * scale, (plate_top + pack_bottom) / 2),
        (.048 * scale, .115 * scale, pack_bottom - plate_top + .0002),
        mats["rubber"], bevel=.0004, parent=root)
    box("FPV plain closed battery pack", (0, .018 * scale, z),
        (.050 * scale, .120 * scale, .057 * scale), mats["paint"],
        bevel=.005 * scale, parent=root)
    for y in (-.021, .055):
        box("FPV pack retaining strap", (0, y * scale, z + .0285 * scale + .0015),
            (.050 * scale + .004, .010 * scale, .003), mats["rubber"],
            bevel=.0008, parent=root)
        for side in (-1, 1):
            box("FPV pack strap side", (side * (.025 * scale + .001), y * scale, z),
                (.002, .010 * scale, .059 * scale), mats["rubber"],
                bevel=.0008, parent=root)
    for side in (-1, 1) if twin else (0,):
        a = (side * .012, .106 * scale, .65 + .028 * scale)
        b = (side * .043, .137 * scale, .65 + .157 * scale)
        cylinder("FPV cosmetic aerial stalk", a, b, .0014 * scale,
                 mats["rubber"], vertices=10, parent=root)
        sphere("FPV closed aerial cap", b, (.009 * scale, .009 * scale, .007 * scale),
               mats["dark"], root, segments=24, rings=12)


def _paddle_stations():
    """Interpolate an artist-defined silhouette so its outline has no sharp kinks."""
    keys = [(.10, .048, -.01), (.24, .075, -.022), (.47, .095, -.035),
            (.70, .076, -.055), (.91, .041, -.079), (1, .001, -.090)]
    samples = []
    for index in range(len(keys) - 1):
        p0, p1 = keys[max(0, index - 1)], keys[index]
        p2, p3 = keys[index + 1], keys[min(len(keys) - 1, index + 2)]
        for step in range(5):
            t = step / 5
            values = [p1[0] + (p2[0] - p1[0]) * t]
            for axis in (1, 2):
                a, b, c, d = p0[axis], p1[axis], p2[axis], p3[axis]
                values.append(.5 * (2 * b + (-a + c) * t
                              + (2 * a - 5 * b + 4 * c - d) * t * t
                              + (-a + 3 * b - 3 * c + d) * t ** 3))
            samples.append(values)
    return [*samples, keys[-1]]


def _blade(name, angle, radius, hand, material, rotor):
    """Visual swept paddles, with an exact nominal tip-sweep radius."""
    stations, sides = _paddle_stations(), 12
    vertices = []
    for reach, half_width, sweep in stations:
        for edge in range(sides):
            a = edge * math.tau / sides
            lateral = hand * (sweep + half_width * math.cos(a)) * radius
            forward = math.sqrt(max(0, (reach * radius) ** 2 - lateral ** 2))
            z = radius * .009 * math.sin(a) + hand * lateral * .18
            vertices.append((forward * math.cos(angle) - lateral * math.sin(angle),
                             forward * math.sin(angle) + lateral * math.cos(angle), z))
    faces = [tuple(reversed(range(sides)))]
    for row in range(len(stations) - 1):
        faces += [(row * sides + i, row * sides + (i + 1) % sides,
                   (row + 1) * sides + (i + 1) % sides, (row + 1) * sides + i)
                  for i in range(sides)]
    faces.append(tuple((len(stations) - 1) * sides + i for i in range(sides)))
    mesh(name, vertices, faces, material, smooth=True, parent=rotor)


def _build(mats, root, inches, scale, front, rear, sensor=False):
    _carbon_surface(mats["carbon"])
    motors = [("rotor_fl", -front[0], -front[1], 1),
              ("rotor_fr", front[0], -front[1], -1),
              ("rotor_rl", -rear[0], rear[1], -1),
              ("rotor_rr", rear[0], rear[1], 1)]
    _frame(mats, root, scale, motors, inches == 13)
    _camera(mats, root, scale, sensor)
    _pack_and_aerial(mats, root, scale, inches == 7)
    moving = {}
    for key, x, y, hand in motors:
        cylinder("FPV motor foot", (x, y, .65), (x, y, .656),
                 .017 * scale, mats["dark"], vertices=24, parent=root)
        cylinder("FPV closed motor bell", (x, y, .656), (x, y, .65 + .027 * scale),
                 .0155 * scale, mats["dark"], vertices=32, parent=root)
        cylinder("FPV motor crown", (x, y, .65 + .027 * scale),
                 (x, y, .65 + .030 * scale), .0135 * scale,
                 mats["metal"], vertices=24, parent=root)
        rotor = bpy.data.objects.new(key, None)
        bpy.context.collection.objects.link(rotor)
        rotor.parent = root
        rotor.location = (x, y, .65 + .033 * scale)
        rotor.rotation_euler.z = .23 if x * y > 0 else .65
        rotor["axis"] = "y"
        rotor["nominal_propeller_diameter_m"] = inches * .0254
        for index in range(3):
            _blade("FPV three-blade propeller", index * math.tau / 3,
                   inches * .0254 / 2, hand, mats["dark"], rotor)
        cylinder("FPV propeller hub", (0, 0, -.002), (0, 0, .003),
                 .008 * scale, mats["dark"], vertices=24, parent=rotor)
        cylinder("FPV plain propeller cap", (0, 0, .003), (0, 0, .009),
                 .0035 * scale, mats["metal"], vertices=6, parent=rotor)
        moving[key] = rotor
    return moving


def build_fpv7inch(mats, root):
    return _build(mats, root, 7, 1, (.126, .100), (.103, .126))


def build_fpv10inch(mats, root):
    return _build(mats, root, 10, 1.25, (.161, .148), (.153, .145))


def build_fpv13inch(mats, root):
    return _build(mats, root, 13, 1.6, (.194, .185), (.194, .185))


def build_fpvlastmile(mats, root):
    return _build(mats, root, 7, 1, (.126, .100), (.103, .126), sensor=True)

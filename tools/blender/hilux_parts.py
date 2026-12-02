"""Original exterior wheels, glass and lighting for the 2016 Hilux study."""

import math

import bpy
from mathutils import Vector

from apache_primitives import box, cylinder, mesh, tube


def material(name, colour, roughness=.4, metallic=0):
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    result.diffuse_color = (*colour, 1)
    shader = result.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    return result


def surface(name, outline, mat, root, edge=None):
    obj = mesh(name, outline, [tuple(range(len(outline)))], mat, parent=root)
    # A thin closed shell remains visible from either exterior inspection angle.
    solid = obj.modifiers.new("Thin external surface", "SOLIDIFY")
    solid.thickness, solid.offset = .002, 0
    if edge:
        tube(name + " rubber surround", outline + outline[:1], .009, edge, root)
    return obj


def _closed_mesh(name, vertices, faces, mat, parent, bevel=0, smooth=False):
    """Keep closed profiles outward, including reflected wheel-face profiles."""
    points = [Vector(vertex) for vertex in vertices]
    volume = sum(points[face[0]].dot(points[face[i]].cross(points[face[i + 1]]))
                 for face in faces for i in range(1, len(face) - 1)) / 6
    if volume < 0:
        faces = [tuple(reversed(face)) for face in faces]
    return mesh(name, vertices, faces, mat, bevel=bevel, smooth=smooth, parent=parent)


def revolve(name, profile, mat, parent, count=64):
    """Closed visible annular section around local X for a tyre or wheel rim."""
    vertices = [(x, radius * math.sin(i * math.tau / count),
                 radius * math.cos(i * math.tau / count))
                for x, radius in profile for i in range(count)]
    faces = []
    for row in range(len(profile)):
        next_row = (row + 1) % len(profile)
        for i in range(count):
            j = (i + 1) % count
            faces.append((row * count + i, row * count + j,
                          next_row * count + j, next_row * count + i))
    return _closed_mesh(name, vertices, faces, mat, parent, smooth=True)


def wheel(name, position, side, mats, root):
    pivot = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent = root
    pivot.location = position
    pivot["axis"] = "x"
    profile = [(-.132, .243), (-.132, .286), (-.127, .333),
               (-.109, .370), (-.079, .382), (.079, .382),
               (.109, .370), (.127, .333), (.132, .286),
               (.132, .243), (.11, .230), (-.11, .230)]
    revolve("265/60R18 visual tyre", profile, mats["rubber"], pivot)
    for ring_x in (-.131, .131):
        for radius in (.276, .329):
            revolve("Fine tyre sidewall rib", [(ring_x - .001, radius - .002),
                    (ring_x + .001, radius - .002), (ring_x + .001, radius + .002),
                    (ring_x - .001, radius + .002)], mats["rubber"], pivot)
    for index in range(48):
        angle = index * math.tau / 48
        for lane in (-1, 0, 1):
            phase = angle + (lane % 2) * .025
            tread = box("Restrained all-terrain tread", (lane * .078,
                        .382 * math.sin(phase), .382 * math.cos(phase)),
                        (.069, .037, .010), mats["rubber"], bevel=0, parent=pivot)
            tread.rotation_euler.x = -phase
    face = side * .135
    cylinder("Dark wheel recess", (face - side * .015, 0, 0), (face, 0, 0),
             .226, mats["dark"], vertices=64, parent=pivot)
    revolve("Silver rim lip", [(face, .211), (face + side * .006, .226),
            (face + side * .014, .226), (face + side * .015, .214),
            (face + side * .007, .201)], mats["metal"], pivot)
    for index in range(6):
        angle = index * math.tau / 6
        # A split visual alloy spoke, referenced to the photographed factory wheel.
        for branch in (-1, 1):
            outline = [(.052, -.013), (.115, -.012), (.205, branch * .038 - .011),
                       (.211, branch * .038 + .011), (.109, .014), (.052, .013)]
            vertices = []
            for depth in (face + side * .003, face + side * .014):
                for radius, tangent in outline:
                    vertices.append((depth, radius * math.sin(angle) + tangent * math.cos(angle),
                                     radius * math.cos(angle) - tangent * math.sin(angle)))
            count = len(outline)
            faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
            faces += [(i, (i + 1) % count, (i + 1) % count + count, i + count)
                      for i in range(count)]
            _closed_mesh("Split alloy spoke", vertices, faces, mats["metal"], pivot, bevel=.002)
    cylinder("Wheel centre", (face, 0, 0), (face + side * .024, 0, 0),
             .067, mats["metal"], vertices=40, parent=pivot)
    cylinder("Wheel centre inset", (face + side * .024, 0, 0), (face + side * .026, 0, 0),
             .038, mats["panel"], vertices=32, parent=pivot)
    for index in range(6):
        angle = index * math.tau / 6
        y, z = .052 * math.sin(angle), .052 * math.cos(angle)
        cylinder("Wheel nut", (face + side * .024, y, z), (face + side * .031, y, z),
                 .006, mats["metal"], vertices=6, parent=pivot)
    return pivot


def _front_sampler(skins):
    """Sample only the closed painted skins, before adding lamp details."""
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    evaluated = [skin.evaluated_get(graph) for skin in skins]

    def point(x, z, offset):
        hits = []
        for skin in evaluated:
            inverse = skin.matrix_local.inverted()
            origin = inverse @ Vector((x, -3, z))
            direction = inverse.to_3x3() @ Vector((0, 1, 0))
            hit, location, _, _ = skin.ray_cast(origin, direction.normalized())
            if hit:
                hits.append((skin.matrix_local @ location).y)
        if not hits:
            raise ValueError("Hilux lamp point missed its exterior skin")
        return (x, min(hits) - offset, z)

    return point


def _front_panel(name, corners, point, offset, mat, root, thickness=.002):
    """A lightly subdivided lamp face follows the rounded nose surface."""
    vertices = []
    columns, rows = 25, 13
    for row in range(rows):
        v = row / (rows - 1)
        for column in range(columns):
            u = column / (columns - 1)
            a = Vector(corners[0]).lerp(Vector(corners[1]), u)
            b = Vector(corners[3]).lerp(Vector(corners[2]), u)
            position = a.lerp(b, v)
            vertices.append(point(position.x, position.z, offset))
    faces = [(row * columns + column, row * columns + column + 1,
              (row + 1) * columns + column + 1, (row + 1) * columns + column)
             for row in range(rows - 1) for column in range(columns - 1)]
    if corners[0][0] > 0:
        faces = [tuple(reversed(face)) for face in faces]
    obj = mesh(name, vertices, faces, mat, smooth=True, parent=root)
    solid = obj.modifiers.new("Thin lamp surface", "SOLIDIFY")
    solid.thickness, solid.offset = thickness, -1


def headlamps(mats, root, skins):
    white = material("Hilux headlamp clear reflector", (.56, .62, .64), .16, .42)
    amber = material("Hilux amber reflector", (.52, .17, .025), .25)
    point = _front_sampler(skins)
    for side in (-1, 1):
        outline = [(side * .48, -2.582, 1.135), (side * .87, -2.473, 1.171),
                   (side * .88, -2.49, 1.018), (side * .50, -2.592, .994)]
        _front_panel("Swept headlamp dark housing", outline, point, .018,
                     mats["dark"], root, thickness=.022)
        inner = [(side * .51, -2.59, 1.119), (side * .845, -2.495, 1.15),
                 (side * .849, -2.505, 1.036), (side * .52, -2.599, 1.012)]
        _front_panel("Swept headlamp lens", inner, point, .032, white, root)
        for x, radius in [(.70, .043), (.565, .031)]:
            _, y, _ = point(side * x, 1.078, .032)
            cylinder("Projector dark surround", (side * x, y - .005, 1.078),
                     (side * x, y - .016, 1.078), radius, mats["dark"], vertices=32, parent=root)
            cylinder("Projector optical lens", (side * x, y - .017, 1.078),
                     (side * x, y - .021, 1.078), radius * .68, mats["glass"],
                     vertices=32, parent=root)
        _front_panel("Amber outer headlamp insert", [(side * .822, -2.512, 1.135),
                (side * .844, -2.506, 1.137), (side * .846, -2.509, 1.052),
                (side * .824, -2.515, 1.048)], point, .040, amber, root)
        strip = []
        for a, b in [((.52, 1.026), (.80, 1.049)), ((.80, 1.049), (.846, 1.092))]:
            for step in range(5):
                fraction = step / 4
                x, z = a[0] + (b[0] - a[0]) * fraction, a[1] + (b[1] - a[1]) * fraction
                strip.append(point(side * x, z, .045))
        tube("Slim headlamp running-light strip", strip, .007, white, root)
        _, fog_y, _ = point(side * .735, .746, .010)
        box("Fog light dark inset", (side * .735, fog_y + .005, .746), (.195, .022, .19),
            mats["dark"], bevel=.04, parent=root)
        cylinder("Fog light silver rim", (side * .735, fog_y - .004, .746),
                 (side * .735, fog_y - .009, .746), .056, mats["metal"], vertices=32, parent=root)
        cylinder("Fog light glass", (side * .735, fog_y - .009, .746),
                 (side * .735, fog_y - .010, .746), .041, white, vertices=32, parent=root)


def tail_lamps(mats, root):
    red = material("Hilux rear red lamp", (.43, .018, .014), .22, .12)
    clear = material("Hilux rear clear lens", (.50, .53, .49), .22, .2)
    for side in (-1, 1):
        box("Rear lamp black gasket", (side * .824, 2.545, 1.043), (.165, .105, .393),
            mats["dark"], bevel=.025, parent=root)
        box("Rear upper red lamp", (side * .824, 2.604, 1.119), (.144, .026, .209),
            red, bevel=.018, parent=root)
        box("Rear clear lamp", (side * .824, 2.607, .974), (.144, .026, .065),
            clear, bevel=.009, parent=root)
        box("Rear lower red lamp", (side * .824, 2.604, .901), (.144, .026, .067),
            red, bevel=.009, parent=root)
        for z in (1.065, 1.13, 1.186):
            box("Rear lamp shallow optical ridge", (side * .824, 2.62, z), (.13, .003, .005),
                red, bevel=.001, parent=root)

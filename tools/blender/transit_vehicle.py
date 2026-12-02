"""Original European Ford Transit L3H3 exterior study in metres, nose -Y.

The 2024 Ford base-series photographs guide the fascia and panel furniture.
L3 envelope and wheelbase follow Ford's dimensional brochure; roof height is
an explicit 2.767 m presentation choice within the published variant range.
"""

import math

import bpy
from mathutils import Vector

from apache_primitives import box, cylinder, mesh, tube
from hilux_parts import revolve, surface
from hilux_vehicle import _cut, _hull

AXLES = (-1.9675, 1.7825)


def _projected_surface(name, outline, project, mat, root, edge=None, steps=12):
    """Tessellate a convex panel before projection so its centre cannot cut the body."""
    centre = tuple(sum(point[k] for point in outline) / len(outline) for k in range(2))
    vertices, faces = [], []
    for index, first in enumerate(outline):
        last = outline[(index + 1) % len(outline)]
        indices = {}
        for i in range(steps + 1):
            for j in range(steps + 1 - i):
                point = tuple(centre[k] + (first[k] - centre[k]) * i / steps +
                              (last[k] - centre[k]) * j / steps for k in range(2))
                indices[i, j] = len(vertices)
                vertices.append(project(*point))
        for i in range(steps):
            for j in range(steps - i):
                faces.append((indices[i, j], indices[i + 1, j], indices[i, j + 1]))
                if i + j < steps - 1:
                    faces.append((indices[i + 1, j], indices[i + 1, j + 1], indices[i, j + 1]))
    panel = mesh(name, vertices, faces, mat, parent=root)
    solid = panel.modifiers.new("Thin projected panel", "SOLIDIFY")
    solid.thickness, solid.offset = .002, 0
    if edge:
        points = []
        for index, first in enumerate(outline):
            last = outline[(index + 1) % len(outline)]
            for i in range(steps):
                point = tuple(first[k] + (last[k] - first[k]) * i / steps for k in range(2))
                points.append(project(*point))
        tube(name + " seated surround", points + points[:1], .007, edge, root)
    return panel


def _shell(mats, root):
    body = _hull("Transit continuous closed steel body", [
        (-2.895, .895, .43, 1.30), (-2.75, .98, .43, 1.39),
        (-2.30, 1.020, .43, 1.49), (-1.60, 1.0295, .43, 2.28),
        (-1.35, 1.0295, .43, 2.58), (-1.05, 1.0295, .43, 2.735),
        (-.65, 1.0295, .43, 2.767), (2.57, 1.0295, .43, 2.767),
        (2.80, 1.012, .43, 2.71), (2.905, .96, .43, 2.60)],
        mats["paint"], root)
    for y in AXLES:
        cutter = cylinder("Temporary wheel arch cut", (-1.3, y, .358),
                          (1.3, y, .358), .424, None, vertices=64)
        _cut(body, cutter)
    bevel = body.modifiers.new("Restrained panel edge rounding", "BEVEL")
    bevel.width, bevel.segments = .006, 2
    box("Opaque underfloor", (0, .10, .425), (1.55, 5.05, .10),
        mats["dark"], bevel=.025, parent=root)
    for side in (-1, 1):
        for y in AXLES:
            surface("Opaque wheel well liner", [(side * .70, y, .358)] +
                    [(side * .70, y + .420 * math.cos(i * math.pi / 32),
                      .358 + .420 * math.sin(i * math.pi / 32)) for i in range(33)],
                    mats["dark"], root)
    return body


def _side_point(body, side, y, z, offset=.004):
    hit, loc, _, _ = body.ray_cast(Vector((side * 3, y, z)), Vector((-side, 0, 0)))
    if not hit:
        raise ValueError(f"Transit side detail misses shell at {y}, {z}")
    return (loc.x + side * offset, y, z)


def _side_details(body, mats, root):
    for side in (-1, 1):
        def line(name, yz, radius=.0026, material="seam"):
            points = []
            for first, last in zip(yz, yz[1:]):
                steps = max(1, math.ceil(math.dist(first, last) / .045))
                for i in range(steps):
                    y, z = [first[k] + (last[k] - first[k]) * i / steps for k in range(2)]
                    points.append(_side_point(body, side, y, z))
            points.append(_side_point(body, side, *yz[-1]))
            tube(name, points, radius, mats[material], root)

        for y in AXLES:
            line("Black wheel arch lip", [(y + .440 * math.cos(a), .358 + .440 * math.sin(a))
                 for a in [.25 + i * (math.pi - .50) / 36 for i in range(37)]], .012, "rubber")
        glass = [(-2.13, 1.44), (-1.57, 2.06), (-1.38, 2.16),
                 (-.91, 2.16), (-.88, 1.43)]
        _projected_surface("Cab door glass", glass,
                           lambda y, z: _side_point(body, side, y, z, .008),
                           mats["glass"], root, mats["rubber"])
        line("Cab quarter glass divider", [(-1.96, 1.45), (-1.59, 2.07)], .007, "rubber")
        line("Cab door shut line", [(-2.15, 1.38), (-1.89, 1.23), (-1.34, 1.06),
             (-1.18, .53), (-.79, .53), (-.79, 2.28), (-1.29, 2.28)], .003)
        # One UK nearside sliding door, with the opposite plain panel retained.
        if side < 0:
            line("Sliding cargo door shut line", [(-.74, .53), (-.74, 2.36),
                 (-.59, 2.45), (.70, 2.45), (.79, 2.34), (.79, .53), (-.74, .53)], .003)
            line("Sliding door rail dark groove", [(.82, 1.28), (2.46, 1.28)], .014, "dark")
            line("Sliding door exposed rail", [(.84, 1.293), (2.44, 1.293)], .005, "metal")
        for start, end in [(-.65, .70), (.88, 2.66)]:
            line("Pressed cargo panel perimeter", [(start, 1.51), (start, 2.20),
                 (start + .12, 2.29), (end - .08, 2.29), (end, 2.20),
                 (end, 1.52), (end - .10, 1.44), (start + .12, 1.44), (start, 1.51)],
                 .003, "panel")
        line("Upper body crease", [(-.66, 2.47), (2.63, 2.47)], .004, "panel")
        for first, last in [(-1.49, -.80), (-.77, 1.30), (2.26, 2.79)]:
            panel = [(first, .56), (last, .56), (last, .78), (first, .78)]
            _projected_surface("Black lower protective side moulding", panel,
                               lambda y, z: _side_point(body, side, y, z, .012),
                               mats["rubber"], root, steps=12)
        for y in ([-.94, -.57] if side < 0 else [-.94]):
            point = _side_point(body, side, y, 1.29, .013)
            box("Black horizontal door handle", point, (.026, .16, .033),
                mats["dark"], bevel=.012, parent=root)
        anchor = _side_point(body, side, -1.89, 1.48)
        cylinder("Mirror lower attachment", anchor, (side * 1.14, -1.88, 1.48),
                 .025, mats["dark"], parent=root)
        box("Tall door mirror casing", (side * 1.157, -1.91, 1.66),
            (.16, .18, .30), mats["dark"], bevel=.045, parent=root)
        box("Opaque mirror glass", (side * 1.157, -1.814, 1.68),
            (.125, .009, .226), mats["metal"], bevel=.022, parent=root)
        box("Mirror indicator lens", (side * 1.228, -1.93, 1.60),
            (.016, .12, .045), mats["foam"], bevel=.008, parent=root)


def _front_point(body, x, z, offset=.009):
    hit, loc, _, _ = body.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))
    if not hit:
        raise ValueError(f"Transit frontal detail misses shell at {x}, {z}")
    return (x, loc.y - offset, z)


def _front(body, mats, root):
    windshield = [(-.88, 1.54), (.88, 1.54), (.81, 2.20), (-.81, 2.20)]
    _projected_surface("Broad sloping front windscreen", windshield,
                       lambda x, z: _front_point(body, x, z),
                       mats["glass"], root, mats["rubber"], steps=20)
    for side in (-1, 1):
        points = [_front_point(body, x, z, .020) for x, z in
                  [(side * .12, 1.555), (side * .32, 1.58), (side * .70, 1.58)]]
        tube("Parked front wiper", points, .006, mats["dark"], root)
        points = [_front_point(body, x, z, .008) for x, z in
                  [(side * .30, 1.465), (side * .73, 1.465)]]
        tube("Bonnet rear ventilation slot", points, .017, mats["dark"], root)
        tube("Bonnet panel crease", [_front_point(body, side * x, z, .007)
             for x, z in [(.58, 1.35), (.67, 1.40), (.80, 1.48)]], .0025, mats["seam"], root)
    box("Full-width dark front bumper", (0, -2.8755, .62), (1.94, .23, .36),
        mats["rubber"], bevel=.070, parent=root)
    grille = [(-.49, .84), (.49, .84), (.59, .99), (.53, 1.23),
              (.43, 1.29), (-.43, 1.29), (-.53, 1.23), (-.59, .99)]
    _projected_surface("Hexagonal upper grille recess", grille,
                       lambda x, z: _front_point(body, x, z, .015),
                       mats["dark"], root, mats["rubber"])
    for z, width in [(1.23, .99), (1.11, 1.08), (.99, 1.06), (.88, .93)]:
        points = [_front_point(body, x, z, .026) for x in (-width / 2, 0, width / 2)]
        tube("Four grille horizontal black bars", points, .015, mats["rubber"], root)
    for x in (-.37, -.18, .18, .37):
        tube("Grille short vertical supports", [_front_point(body, x, z, .022)
             for z in (.89, 1.22)], .007, mats["rubber"], root)
    badge = [_front_point(body, .073 * math.cos(i * math.tau / 40),
                          1.135 + .031 * math.sin(i * math.tau / 40), .044) for i in range(41)]
    tube("Oval grille badge outline", badge, .004, mats["metal"], root)
    box("Blank front registration plate", (0, -2.994, .738), (.43, .006, .095),
        mats["foam"], bevel=.005, parent=root)
    intake = [(-.49, -2.994, .590), (-.44, -2.994, .602), (.44, -2.994, .602),
              (.49, -2.994, .590), (.44, -2.994, .484), (-.44, -2.994, .484)]
    surface("Lower bumper intake", intake, mats["dark"], root, mats["rubber"])
    tube("Lower intake horizontal grille bar", [(-.45, -2.998, .54), (.45, -2.998, .54)],
         .007, mats["rubber"], root)
    for x in (-.38, -.19, 0, .19, .38):
        box("Lower intake support", (x, -2.997, .543), (.012, .006, .09),
            mats["rubber"], bevel=.002, parent=root)
    for side in (-1, 1):
        lamps = [(side * .62, 1.27), (side * .87, 1.31), (side * .92, 1.26),
                 (side * .91, 1.11), (side * .67, 1.095), (side * .63, 1.13)]
        _projected_surface("Swept headlamp black housing", lamps,
                           lambda x, z: _front_point(body, x, z, .012),
                           mats["dark"], root, mats["rubber"])
        inset = [(side * .765 + (x - side * .765) * .81, 1.20 + (z - 1.20) * .70)
                 for x, z in lamps]
        _projected_surface("Continuous headlamp reflector surround", inset,
                           lambda x, z: _front_point(body, x, z, .019), mats["metal"], root)
        for x in (.69, .82):
            lens = [(side * x + .044 * math.cos(i * math.tau / 20),
                     1.20 + .042 * math.sin(i * math.tau / 20)) for i in range(20)]
            _projected_surface("Headlamp optical bowl", lens,
                               lambda px, z: _front_point(body, px, z, .026),
                               mats["foam"], root, steps=3)
        fog = [(-.12, -.043), (-.10, .055), (.10, .055), (.12, .023), (.075, -.055), (-.09, -.055)]
        outer = [(side * .73 + side * x, -2.994, .650 + z) for x, z in fog]
        surface("Shaped blank fog-lamp surround", outer, mats["dark"], root, mats["rubber"])
        inner = [(side * .73 + side * x * .70, -2.997, .650 + z * .62) for x, z in fog]
        surface("Inset base-series fog-lamp blank", inner, mats["rubber"], root)


def _rear(mats, root):
    # Rear face is deliberately solid: door outlines and glazing blanks are exterior furniture.
    for side in (-1, 1):
        box("Closed rear cargo door", (side * .454, 2.912, 1.63), (.894, .028, 1.88),
            mats["paint"], bevel=.058, parent=root)
        tube("Rear stamped window blank", [(side * x, 2.932, z) for x, z in
             [(.08, 1.60), (.81, 1.60), (.84, 1.70), (.84, 2.21),
              (.77, 2.29), (.13, 2.29), (.08, 2.21), (.08, 1.60)]], .003, mats["panel"], root)
        for z in (1.00, 2.17):
            box("Rear cargo door hinge", (side * .907, 2.938, z), (.09, .055, .095),
                mats["metal"], bevel=.016, parent=root)
        box("Vertical tail lamp surround", (side * .942, 2.875, 1.095), (.105, .10, .55),
            mats["dark"], bevel=.025, parent=root)
        for z, height, key in [(1.27, .18, "marking_red"), (1.115, .10, "foam"),
                                (.965, .17, "marking_red")]:
            box("Rear lamp lens", (side * .942, 2.930, z), (.085, .018, height),
                mats[key], bevel=.012, parent=root)
    box("Rear door handle", (.15, 2.949, 1.36), (.16, .027, .038),
        mats["dark"], bevel=.012, parent=root)
    box("Rear black bumper", (0, 2.893, .57), (1.98, .195, .25),
        mats["rubber"], bevel=.045, parent=root)
    box("Blank rear plate", (0, 2.994, .625), (.42, .006, .10),
        mats["warning"], bevel=.005, parent=root)
    box("High rear brake-light casing", (0, 2.877, 2.61), (.32, .070, .065),
        mats["dark"], bevel=.022, parent=root)
    box("High rear brake-light lens", (0, 2.917, 2.613), (.24, .012, .022),
        mats["marking_red"], bevel=.006, parent=root)


def _wheel(name, position, side, mats, root):
    pivot = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent, pivot.location = root, position
    profile = [(-.118, .204), (-.118, .275), (-.10, .328), (-.075, .355),
               (.075, .355), (.10, .328), (.118, .275), (.118, .204),
               (.095, .195), (-.095, .195)]
    revolve("235/65R16 visual road tyre", profile, mats["rubber"], pivot, count=48)
    for i in range(44):
        a = i * math.tau / 44
        for lane in (-1, 1):
            tread = box("Fine road tyre tread", (lane * .053, .355 * math.sin(a),
                        .355 * math.cos(a)), (.080, .028, .006), mats["rubber"], bevel=0, parent=pivot)
            tread.rotation_euler.x = -a
    face = side * .119
    cylinder("Steel wheel dark recess", (face - side * .02, 0, 0), (face, 0, 0),
             .204, mats["dark"], vertices=48, parent=pivot)
    revolve("Steel wheel pressed rim", [(face, .19), (face + side * .006, .207),
            (face + side * .014, .207), (face + side * .014, .187)], mats["metal"], pivot, count=48)
    cylinder("Plain steel wheel face", (face, 0, 0), (face + side * .013, 0, 0),
             .177, mats["metal"], vertices=48, parent=pivot)
    for i in range(10):
        a = i * math.tau / 10
        cylinder("Steel wheel vent recess", (face + side * .014, .141 * math.sin(a), .141 * math.cos(a)),
                 (face + side * .015, .141 * math.sin(a), .141 * math.cos(a)),
                 .023, mats["dark"], vertices=12, parent=pivot)
    cylinder("Dark centre cap", (face + side * .013, 0, 0), (face + side * .029, 0, 0),
             .071, mats["dark"], vertices=32, parent=pivot)
    for i in range(5):
        a = i * math.tau / 5
        cylinder("Five visible wheel bolts", (face + side * .013, .087 * math.sin(a), .087 * math.cos(a)),
                 (face + side * .024, .087 * math.sin(a), .087 * math.cos(a)),
                 .012, mats["metal"], vertices=6, parent=pivot)
    return pivot


def build_transit(mats, root):
    """Build the empty closed white panel van and four local-X wheel pivots."""
    body = _shell(mats, root)
    bpy.context.view_layer.update()
    skin = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    _side_details(skin, mats, root)
    _front(skin, mats, root)
    _rear(mats, root)
    moving = {}
    for prefix, y in zip(("f", "r"), AXLES):
        for side, suffix in [(-1, "l"), (1, "r")]:
            key = f"wheel_{prefix}{suffix}"
            moving[key] = _wheel(key, (side * .885, y, .358), side, mats, root)
    return moving

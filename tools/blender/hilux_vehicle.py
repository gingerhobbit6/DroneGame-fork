"""Photograph-led 2016 eighth-generation Hilux Double Cab visual study.

Toyota's 2016 launch dimensions and exterior gallery guide this original
closed game shell. Olive paint is a game colour, not an asserted factory finish.
Blender metres, nose -Y, Z up. Wheels rotate around local X.
"""

import math

import bpy
from mathutils import Vector

from apache_primitives import box, cylinder, mesh, sphere, tube
from hilux_parts import headlamps, surface, tail_lamps, wheel

FRONT_AXLE, REAR_AXLE = -1.665, 1.420


def _hull(name, sections, mat, root):
    count = 40
    vertices = []
    for y, width, low, high in sections:
        for index in range(count):
            angle = index * math.tau / count
            x, z = math.cos(angle), math.sin(angle)
            x = math.copysign(abs(x) ** .24, x)
            z = math.copysign(abs(z) ** .24, z)
            vertices.append((width * x, y, (low + high) / 2 + (high - low) / 2 * z))
    faces = [tuple(reversed(range(count)))]
    for row in range(len(sections) - 1):
        for index in range(count):
            next_index = (index + 1) % count
            faces.append((row * count + index, row * count + next_index,
                          (row + 1) * count + next_index, (row + 1) * count + index))
    faces.append(tuple((len(sections) - 1) * count + index for index in range(count)))
    # Correct outward winding before the exact Boolean wheel/deck cuts.
    return mesh(name, vertices, [tuple(reversed(face)) for face in faces],
                mat, smooth=True, parent=root)


def _cut(object_, cutter):
    bpy.ops.object.select_all(action="DESELECT")
    object_.select_set(True)
    bpy.context.view_layer.objects.active = object_
    modifier = object_.modifiers.new("Visible exterior opening", "BOOLEAN")
    modifier.operation, modifier.solver, modifier.object = "DIFFERENCE", "EXACT", cutter
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def _body(mats, root):
    body = _hull("Continuous Hilux lower body", [
        (-2.59, .79, .56, 1.12), (-2.48, .865, .49, 1.18),
        (-2.24, .912, .49, 1.22), (-1.90, .9275, .49, 1.25),
        (-1.38, .900, .47, 1.29), (-1.06, .882, .47, 1.28),
        (-.55, .891, .47, 1.255), (.43, .900, .48, 1.26),
        (.86, .890, .50, 1.27), (.97, .911, .51, 1.26),
        (1.42, .9275, .51, 1.25), (2.35, .909, .53, 1.26),
        (2.58, .850, .56, 1.23)], mats["paint"], root)
    for y in (FRONT_AXLE, REAR_AXLE):
        cutter = cylinder("Temporary wheel opening", (-1.4, y, .388),
                          (1.4, y, .388), .466, None, vertices=64)
        _cut(body, cutter)
    cutter = box("Temporary cargo deck opening", (0, 1.7575, 1.40),
                 (1.58, 1.525, 1.28), None, bevel=0)
    _cut(body, cutter)
    bevel = body.modifiers.new("Small painted panel edge rounding", "BEVEL")
    bevel.width, bevel.segments = .009, 2
    box("Closed dark underbody", (0, 0, .438), (1.13, 4.55, .12),
        mats["dark"], bevel=.06, parent=root)
    for side in (-1, 1):
        for y in (FRONT_AXLE, REAR_AXLE):
            points = [(side * .925, y + .473 * math.cos(angle),
                       .388 + .473 * math.sin(angle))
                      for angle in [.22 + (math.pi - .44) * i / 28 for i in range(29)]]
            tube("Painted wheel-arch lip", points, .018, mats["paint"], root)
            inner = [(side * .899, py, pz - .009) for _, py, pz in points]
            tube("Wheel-arch dark inner edge", inner, .014, mats["dark"], root)
            lining = [(side * .58, y, .388)]
            lining += [(side * .58, y + .463 * math.cos(i * math.pi / 32),
                        .388 + .463 * math.sin(i * math.pi / 32)) for i in range(33)]
            surface("Opaque cosmetic wheel-well liner", lining, mats["dark"], root)
        tube("Bonnet edge shut line", [(side * .75, -2.48, 1.185),
             (side * .75, -1.95, 1.257), (side * .78, -1.40, 1.297),
             (side * .82, -1.12, 1.288)], .0032, mats["seam"], root)
        box("Side step tread", (side * .918, -.12, .411), (.145, 2.09, .048),
            mats["rubber"], bevel=.016, parent=root)
        tube("Side step outer rail", [(side * .99, -1.14, .397),
             (side * .99, .88, .397)], .022, mats["metal"], root)
    return body


def _cab(mats, root):
    rows = [(-1.105, .84, 1.30), (-.68, .765, 1.77),
            (-.56, .755, 1.815), (.58, .755, 1.81),
            (.68, .77, 1.78), (.87, .855, 1.28)]
    vertices = []
    for y, width, height in rows:
        vertices.extend([(-.88, y, 1.225), (.88, y, 1.225),
                         (width, y, height), (-width, y, height)])
    faces = [(3, 2, 1, 0)]
    for row in range(len(rows) - 1):
        for index in range(4):
            faces.append((row * 4 + index, row * 4 + (index + 1) % 4,
                          (row + 1) * 4 + (index + 1) % 4, (row + 1) * 4 + index))
    faces.append(tuple((len(rows) - 1) * 4 + i for i in range(4)))
    mesh("Double cab closed shell", vertices, [tuple(reversed(face)) for face in faces], mats["paint"],
         bevel=.030, smooth=True, parent=root)
    surface("Front windscreen", [(-.785, -1.097, 1.32), (.785, -1.097, 1.32),
            (.688, -.710, 1.748), (-.688, -.710, 1.748)],
            mats["glass"], root, mats["rubber"])
    for side in (-1, 1):
        def window(name, yz):
            points = [(side * (.887 - (z - 1.225) * .212), y, z) for y, z in yz]
            surface(name, points, mats["glass"], root, mats["rubber"])
        window("Front door glass", [(-.982, 1.305), (-.080, 1.292),
               (-.080, 1.754), (-.560, 1.744)])
        window("Rear door glass", [(.075, 1.292), (.765, 1.31),
               (.626, 1.740), (.075, 1.754)])
        for y in (-1.065, -.005, .852):
            tube("Fine door shut line", [(side * .897, y, 1.253),
                 (side * .906, y, 1.13), (side * .891, y, .58)], .0032, mats["seam"], root)
        tube("Lower door shut line", [(side * .891, -1.05, .58),
             (side * .891, .83, .58)], .0032, mats["seam"], root)
        for y in (-.24, .65):
            box("Door handle dark recess", (side * .909, y, 1.154), (.015, .18, .045),
                mats["dark"], bevel=.018, parent=root)
            box("Door handle", (side * .924, y - .008, 1.161), (.028, .14, .024),
                mats["metal"], bevel=.010, parent=root)
        cylinder("Door mirror stem", (side * .86, -.93, 1.35),
                 (side * .99, -.94, 1.37), .022, mats["dark"], parent=root)
        box("Door mirror shell", (side * 1.02, -.94, 1.402), (.19, .18, .12),
            mats["paint"], bevel=.035, parent=root)
        box("Opaque mirror face", (side * 1.024, -.843, 1.402), (.15, .008, .088),
            mats["metal"], bevel=.025, parent=root)
        tube("Roof rain gutter", [(side * .735, -.50, 1.803),
             (side * .735, .53, 1.803)], .003, mats["seam"], root)
    surface("Rear cab window", [(-.70, .859, 1.34), (-.655, .727, 1.69),
            (.655, .727, 1.69), (.70, .859, 1.34)], mats["glass"], root, mats["rubber"])
    for side in (-1, 1):
        tube("Windscreen wiper", [(side * .15, -1.101, 1.327),
             (side * .31, -1.071, 1.36), (side * .66, -1.071, 1.36)], .006, mats["dark"], root)
    # No aerial above the roof: the presentation height remains the stated body height.


def _deck(mats, root, body):
    box("Empty ribbed cargo deck floor", (0, 1.76, .785), (1.57, 1.51, .034),
        mats["dark"], bevel=.008, parent=root)
    for x in [index * .10 for index in range(-7, 8)]:
        box("Cargo deck shallow rib", (x, 1.76, .808), (.028, 1.47, .014),
            mats["dark"], bevel=.006, parent=root)
    for side in (-1, 1):
        box("Cargo deck wheel hump", (side * .688, REAR_AXLE, .864), (.277, .73, .264),
            mats["dark"], bevel=.10, parent=root)
        box("Cargo deck inner side", (side * .786, 1.757, 1.007), (.018, 1.51, .454),
            mats["dark"], bevel=.007, parent=root)
        bpy.context.view_layer.update()
        skin = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        vertices = []
        for index in range(21):
            y = .98 + (2.53 - .98) * index / 20
            for x in (side * .796, side * .846):
                hit, location, _, _ = skin.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1)))
                if not hit:
                    raise ValueError("Hilux bed cap missed the painted bed side")
                vertices.append((x, y, location.z + .005))
        faces = [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(20)]
        if side < 0:
            faces = [tuple(reversed(face)) for face in faces]
        cap = mesh("Seated flat cargo deck rail cap", vertices, faces, mats["rubber"], parent=root)
        solid = cap.modifiers.new("Bed cap thickness", "SOLIDIFY")
        solid.thickness, solid.offset = .008, -1
    box("Cargo deck front wall", (0, .998, 1.010), (1.57, .022, .45),
        mats["dark"], bevel=.007, parent=root)
    box("Closed tailgate inside", (0, 2.515, 1.008), (1.55, .025, .43),
        mats["dark"], bevel=.008, parent=root)
    for side in (-1, 1):
        tube("Tailgate side shut line", [(side * .736, 2.587, 1.235),
             (side * .736, 2.595, .844)], .0034, mats["seam"], root)
    box("Tailgate handle surround", (0, 2.597, 1.15), (.25, .025, .071),
        mats["dark"], bevel=.015, parent=root)
    box("Tailgate handle", (0, 2.614, 1.166), (.175, .019, .024),
        mats["metal"], bevel=.008, parent=root)
    box("Rear step bumper", (0, 2.558, .626), (1.83, .214, .165),
        mats["metal"], bevel=.04, parent=root)
    box("Rear bumper rubber step", (0, 2.565, .717), (1.76, .18, .025),
        mats["rubber"], bevel=.014, parent=root)
    box("Blank rear plate", (0, 2.662, .642), (.40, .006, .10),
        mats["dark"], bevel=.006, parent=root)


def _nose(mats, root, body):
    bumper = box("Sculpted front bumper", (0, -2.502, .742), (1.79, .285, .365),
        mats["paint"], bevel=.09, parent=root)
    box("Upper grille dark opening", (0, -2.605, 1.075), (1.01, .035, .244),
        mats["dark"], bevel=.025, parent=root)
    for z, width in [(1.183, 1.03), (1.095, 1.00), (1.002, .96)]:
        tube("2016 grille horizontal bright trim", [(-width / 2, -2.624, z),
             (0, -2.644, z - .008), (width / 2, -2.624, z)], .016, mats["metal"], root)
    box("Lower grille opening", (0, -2.643, .758), (1.01, .024, .244),
        mats["dark"], bevel=.025, parent=root)
    for z in (.681, .722, .763, .804, .845):
        box("Lower grille horizontal slat", (0, -2.660, z), (.93, .008, .009),
            mats["panel"], bevel=.002, parent=root)
    for x in (-.32, -.16, 0, .16, .32):
        box("Lower grille vertical slat", (x, -2.660, .763), (.006, .006, .19),
            mats["panel"], bevel=.001, parent=root)
    box("Blank front plate", (0, -2.661, .744), (.40, .008, .095),
        mats["dark"], bevel=.006, parent=root)
    # Three intersecting oval outlines are a visual badge, without a texture asset.
    for width, height in [(.075, .048), (.031, .047), (.070, .019)]:
        points = [(width * math.cos(i * math.tau / 48), -2.661,
                   1.096 + height * math.sin(i * math.tau / 48)) for i in range(49)]
        tube("Oval grille emblem", points, .004, mats["metal"], root)
    headlamps(mats, root, (body, bumper))


def build_hilux(mats, root):
    """Create a closed-cab, empty-deck visual model and four independent wheels."""
    body = _body(mats, root)
    _cab(mats, root)
    _deck(mats, root, body)
    _nose(mats, root, body)
    tail_lamps(mats, root)
    moving = {}
    for front, y, half_track in [(True, FRONT_AXLE, .7675), (False, REAR_AXLE, .775)]:
        for side, suffix in [(-1, "l"), (1, "r")]:
            key = f"wheel_{'f' if front else 'r'}{suffix}"
            moving[key] = wheel(key, (side * half_track, y, .388), side, mats, root)
    return moving

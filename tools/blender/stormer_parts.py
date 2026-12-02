"""Static exterior art primitives for the Stormer study, not vehicle mechanics."""

import math

from apache_primitives import box, cylinder as primitive_cylinder, mesh, tube


def cylinder(*args, **kwargs):
    """Keep opaque cap and window planes flat while smoothing rounded sides."""
    obj = primitive_cylinder(*args, **kwargs)
    for face in obj.data.polygons:
        if len(face.vertices) > 4:
            face.use_smooth = False
    return obj


def side_prism(name, outline, half_width, material, root, bevel=.015):
    n = len(outline)
    vertices = [(x, y, z) for x in (-half_width, half_width) for y, z in outline]
    faces = [tuple(reversed(range(n))), tuple(range(n, n * 2))]
    faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return mesh(name, vertices, faces, material, bevel=bevel, parent=root)


def track_path():
    points = []
    # The path is an artist's capsule silhouette, not a working track assembly.
    for centre, start in [(1.98, -math.pi / 2), (-1.98, math.pi / 2)]:
        for i in range(17):
            angle = start + i * math.pi / 16
            points.append((centre + .47 * math.cos(angle), .4955 + .47 * math.sin(angle)))
    return points


def track_belt(side, mats, root):
    path = track_path()
    n = len(path)
    vertices = [(side * x, y, z) for x in (.94, 1.38)
                for y, z in path]
    # A closed flat-backed belt under the individual decorative pads.
    inner = [(y * .985, .4955 + (z - .4955) * .87) for y, z in path]
    vertices += [(side * x, y, z) for x in (.94, 1.38) for y, z in inner]
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces.extend([(i, j, n + j, n + i),
                      (2*n+i, 3*n+i, 3*n+j, 2*n+j),
                      (i, 2*n+i, 2*n+j, j),
                      (n+i, n+j, 3*n+j, 3*n+i)])
    mesh(f"Stormer static track belt {side}", vertices, faces, mats["rubber"], parent=root)
    segments = []
    total = 0
    for i, a in enumerate(path):
        b = path[(i + 1) % n]
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        segments.append((total, length, a, b))
        total += length
    for index in range(78):
        distance = index * total / 78
        offset, length, a, b = next(s for s in segments if s[0]+s[1] >= distance)
        t = (distance - offset) / length
        y, z = a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1])
        pad = box("Stormer static tread plate", (side * 1.16, y, z),
                  (.46, .108, .043), mats["metal"], bevel=.006, parent=root)
        pad.rotation_euler.x = math.atan2(b[1]-a[1], b[0]-a[0])
        grip = box("Stormer rubber tread pad", (side * 1.16, y, z),
                   (.29, .074, .051), mats["rubber"], bevel=.004, parent=root)
        grip.rotation_euler.x = pad.rotation_euler.x


def roadwheel(side, y, z, radius, mats, root, end=False):
    cylinder("Stormer tyre", (side*.99, y, z), (side*1.32, y, z), radius,
             mats["rubber"], vertices=32, parent=root)
    cylinder("Stormer wheel disc", (side*1.315, y, z), (side*1.345, y, z),
             radius*.83, mats["paint"], vertices=32, parent=root)
    cylinder("Stormer wheel recessed disc", (side*1.344, y, z), (side*1.352, y, z),
             radius*.58, mats["panel"], vertices=28, parent=root)
    cylinder("Stormer wheel hub", (side*1.35, y, z), (side*1.39, y, z),
             radius*.24, mats["paint"], vertices=24, parent=root)
    for i in range(6):
        angle = i * math.tau / 6
        yy, zz = y+radius*.42*math.cos(angle), z+radius*.42*math.sin(angle)
        cylinder("Stormer wheel bolt", (side*1.351, yy, zz),
                 (side*1.362, yy, zz), .017, mats["metal"], vertices=6, parent=root)
    if end:
        for i in range(14):
            angle = i * math.tau / 14
            yy, zz = y+radius*.91*math.cos(angle), z+radius*.91*math.sin(angle)
            tooth = box("Stormer end-wheel tooth", (side*1.19, yy, zz),
                        (.29, .068, .075), mats["metal"], bevel=.006, parent=root)
            tooth.rotation_euler.x = angle


def tracks(mats, root):
    for side in (-1, 1):
        track_belt(side, mats, root)
        for y in (-1.55, -.93, -.31, .31, .93, 1.55):
            roadwheel(side, y, .385, .30, mats, root)
        for y in (-2.12, 2.12):
            roadwheel(side, y, .61, .28, mats, root, end=True)


def lamp(side, mats, root):
    x, y, z = side * .72, -2.61, .96
    cylinder("Stormer headlight casing", (x, y+.06, z), (x, y-.045, z),
             .105, mats["dark"], vertices=24, parent=root)
    cylinder("Stormer headlight lens", (x, y-.046, z), (x, y-.05, z),
             .083, mats["glass"], vertices=24, parent=root)
    for xx in (x-.13, x+.13):
        tube("Stormer lamp guard", [(xx, y+.03, z-.14),
             (xx, y-.11, z-.14), (xx, y-.11, z+.14),
             (xx, y+.03, z+.14)], .013, mats["paint"], root)
    for zz in (z-.14, z, z+.14):
        cylinder("Stormer lamp cage bar", (x-.13, y-.11, zz),
                 (x+.13, y-.11, zz), .010, mats["paint"], vertices=8, parent=root)


def closed_canister(side, column, row, mats, root):
    # Solid visual envelope. No missile, bore, ignition or internal hardware.
    x = side * (.65 + column * .29)
    z = 2.56 + row * .30
    front, rear = -.23, 1.52
    cylinder("Stormer sealed exterior canister", (x, front, z), (x, rear, z),
             .122, mats["paint"], vertices=12, parent=root)
    for y in (front+.06, .46, rear-.09):
        cylinder("Stormer canister external band", (x, y-.024, z), (x, y+.024, z),
                 .130, mats["panel"], vertices=12, parent=root)
    cylinder("Stormer closed front cap", (x, front-.015, z), (x, front+.015, z),
             .115, mats["dark"], vertices=24, parent=root)
    cylinder("Stormer front cap face", (x, front-.018, z), (x, front-.014, z),
             .092, mats["panel"], vertices=24, parent=root)
    cylinder("Stormer closed rear cap", (x, rear-.01, z), (x, rear+.02, z),
             .115, mats["panel"], vertices=20, parent=root)

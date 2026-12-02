"""Static exterior geometry for the representative tracked cargo vehicle."""

import math

from mathutils import Vector

from apache_primitives import box, cylinder, mesh, tube


def side_prism(name, x, width, outline, material, root, bevel=.012):
    """Extrude an exterior Y/Z outline across the track-pod width."""
    n = len(outline)
    vertices = [(x - width / 2, y, z) for y, z in outline]
    vertices += [(x + width / 2, y, z) for y, z in outline]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return mesh(name, vertices, faces, material, bevel=bevel, parent=root)


def beam(name, a, b, width, depth, material, root):
    a, b = Vector(a), Vector(b)
    obj = box(name, (a + b) / 2, (width, depth, (b - a).length),
              material, bevel=min(width, depth) * .2, parent=root)
    obj.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return obj


def flat_caps(obj):
    """Keep shallow closed covers flat rather than shading them like domes."""
    for face in obj.data.polygons:
        if len(face.vertices) > 4:
            face.use_smooth = False
    return obj


def _belt_path(distance):
    """Point, tangent and outward normal on a cosmetic stadium outline."""
    straight, radius = 1.52, .445
    arc = math.pi * radius
    d = distance % (2 * straight + 2 * arc)
    if d < straight:
        return (-.76 + d, .935), (1, 0), (0, 1)
    d -= straight
    if d < arc:
        a = d / radius
        return (.76 + radius * math.sin(a), .49 + radius * math.cos(a)), (
            math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))
    d -= arc
    if d < straight:
        return (.76 - d, .045), (-1, 0), (0, -1)
    a = (d - straight) / radius + math.pi
    return (-.76 + radius * math.sin(a), .49 + radius * math.cos(a)), (
        math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))


def track_belt(x, mats, root):
    """Closed static rubber loop and original repeated surface relief."""
    length = 3.04 + math.tau * .445
    samples = 88
    vertices = []
    for xx in (x - .23, x + .23):
        for inset in (0, .055):
            for i in range(samples):
                (y, z), _, (ny, nz) = _belt_path(i * length / samples)
                vertices.append((xx, y - inset * ny, z - inset * nz))
    faces = []
    for i in range(samples):
        j = (i + 1) % samples
        faces += [(i, j, 2 * samples + j, 2 * samples + i),
                  (samples + j, samples + i, 3 * samples + i, 3 * samples + j),
                  (i, samples + i, samples + j, j),
                  (2 * samples + j, 3 * samples + j, 3 * samples + i, 2 * samples + i)]
    mesh("Closed static rubber track", vertices, faces, mats["rubber"], parent=root)
    for i in range(64):
        (y, z), (ty, tz), (ny, nz) = _belt_path(i * length / 64)
        obj = box("Rubber tread pad", (x, y + ny * .0175, z + nz * .0175),
                  (.48, .074, .035), mats["rubber"], bevel=.006, parent=root)
        obj.rotation_euler.x = math.atan2(tz, ty)
        # Raised diamond bands are visual tread marks, not a mechanical belt.
        for offset in (-.15, 0, .15):
            points = []
            for dx, along in [(-.065, 0), (0, .024), (.065, 0), (0, -.024), (-.065, 0)]:
                points.append((x + offset + dx, y + ty * along + ny * .040,
                               z + tz * along + nz * .040))
            tube("Diamond tread surface", points, .005, mats["dark"], root)


def wheels(x, mats, root):
    """Visible closed wheel faces only; the chassis conceals all internals."""
    sign = -1 if x < 0 else 1
    for y in (-.72, -.43, -.14, .15, .44, .73):
        cylinder("Cosmetic road wheel tyre", (x - sign * .13, y, .171),
                 (x + sign * .235, y, .171), .117, mats["rubber"],
                 vertices=32, parent=root)
        xx = x + sign * .239
        flat_caps(cylinder("Closed road wheel disc", (xx - sign * .008, y, .171),
                           (xx, y, .171), .084, mats["panel"], vertices=24, parent=root))
        cylinder("Road wheel hub cover", (xx, y, .171),
                 (xx + sign * .004, y, .171), .028,
                 mats["dark"], vertices=20, parent=root)
        for i in range(6):
            a = i * math.tau / 6
            yy, zz = y + .059 * math.cos(a), .171 + .059 * math.sin(a)
            cylinder("Wheel-face recessed mark", (xx, yy, zz),
                     (xx + sign * .001, yy, zz), .008,
                     mats["dark"], vertices=10, parent=root)
    for y in (-.76, .76):
        cylinder("Closed end-wheel exterior", (x - sign * .14, y, .49),
                 (x + sign * .22, y, .49), .390,
                 mats["dark"], vertices=48, parent=root)


def lattice_grille(x, y_min, y_max, z_min, z_max, mats, root, outward):
    """Clipped diagonal bars over an opaque panel, with no exposed internals."""
    box("Side grille dark backing", (x, (y_min + y_max) / 2, (z_min + z_max) / 2),
        (.007, y_max - y_min, z_max - z_min), mats["dark"], bevel=.015, parent=root)
    outside = x + outward * .008
    for slope in (-.48, .48):
        for i in range(-10, 16):
            intercept = i * .135
            cuts = []
            for y in (y_min, y_max):
                z = slope * y + intercept
                if z_min <= z <= z_max:
                    cuts.append((outside, y, z))
            for z in (z_min, z_max):
                y = (z - intercept) / slope
                if y_min <= y <= y_max:
                    cuts.append((outside, y, z))
            if len(cuts) >= 2:
                beam("Diagonal protective grille", cuts[0], cuts[1],
                     .011, .013, mats["paint"], root)
    for z in (z_min, z_max):
        box("Grille horizontal frame", (outside, (y_min + y_max) / 2, z),
            (.014, y_max - y_min + .025, .022), mats["panel"], bevel=.004, parent=root)
    for y in (y_min, y_max):
        box("Grille upright frame", (outside, y, (z_min + z_max) / 2),
            (.014, .024, z_max - z_min), mats["panel"], bevel=.004, parent=root)


def bolt(name, point, direction, mat, root, radius=.009):
    a, d = Vector(point), Vector(direction).normalized()
    return cylinder(name, a, a + d * .004, radius, mat, vertices=6, parent=root)

"""Original exterior study of the white Gerbera photographed by HUR in 2024.

The photographed foam skin, single central fin and clipped delta distinguish
this baseline from Shahed-136 and later Gerbera-2. Dimensions are an artistic
scale estimate, not surveyed drawings. Metres, nose -Y, Z up.
"""

import math

import bpy

from apache_primitives import box, cylinder, mesh, tube

BODY_SECTIONS = [(-1.17, .027, .042), (-1.11, .067, .070),
                 (-.94, .121, .109), (-.76, .147, .123),
                 (-.43, .149, .123), (.12, .143, .119),
                 (.61, .136, .111), (.87, .128, .102)]
WING_STATIONS = [(.11, -.69, .87), (.34, -.41, .87), (.60, -.30, .87),
                 (.94, -.04, .87), (1.19, .17, .87), (1.25, .27, .77)]
WING_FRACTIONS = [0, .06, .20, .42, .70, .91, 1]


def _interpolate(value, rows):
    for start, end in zip(rows, rows[1:]):
        if value <= end[0]:
            amount = max(0, min(1, (value - start[0]) / (end[0] - start[0])))
            return tuple(a + (b - a) * amount for a, b in zip(start[1:], end[1:]))
    return tuple(rows[-1][1:])


def _wing_height(x, y):
    """Follow the actual sampled mesh surface so tape does not float above it."""
    lead, rear = _interpolate(abs(x), WING_STATIONS)
    fraction = (y - lead) / (rear - lead)
    heights = [(f, .651 + math.sin(f * math.pi) ** .7 * .031)
               for f in WING_FRACTIONS]
    return _interpolate(fraction, heights)[0]


def _solid(name, outline, material, parent, thickness=.008, axis=2, bevel=.002):
    vertices = []
    for offset in (-thickness / 2, thickness / 2):
        for point in outline:
            coordinate = list(point)
            coordinate[axis] += offset
            vertices.append(tuple(coordinate))
    count = len(outline)
    faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
    faces += [(i, (i + 1) % count, (i + 1) % count + count, i + count)
              for i in range(count)]
    return mesh(name, vertices, faces, material, bevel=bevel, parent=parent)


def _body(materials, root):
    vertices = []
    profile = [(-.72, 1), (.72, 1), (1, .72), (1, -.72),
               (.72, -1), (-.72, -1), (-1, -.72), (-1, .72)]
    for y, width, height in BODY_SECTIONS:
        vertices.extend((x * width, y, .71 + z * height) for x, z in profile)
    faces = [tuple(reversed(range(8)))]
    for row in range(len(BODY_SECTIONS) - 1):
        for i in range(8):
            faces.append((row * 8 + i, row * 8 + (i + 1) % 8,
                          (row + 1) * 8 + (i + 1) % 8, (row + 1) * 8 + i))
    faces.append(tuple((len(BODY_SECTIONS) - 1) * 8 + i for i in range(8)))
    mesh("Chamfered foam fuselage", vertices, faces, materials["paint"],
         bevel=.009, parent=root)
    # The photographed open access bays are represented by closed visual lids.
    for y, length, z in [(-.50, .32, .836), (-.02, .22, .831)]:
        box("Closed foam access lid", (0, y, z), (.194, length, .008),
            materials["panel"], bevel=.006, parent=root)
        for side in (-1, 1):
            box("Access lid tape tab", (side * .105, y, z - .001),
                (.028, .055, .004), materials["dark"], bevel=.001, parent=root)
    for y in (-.73, .40):
        width, height = _interpolate(y, BODY_SECTIONS)
        tube("Fine foam mould joint", [(-width - .0005, y, .71 + .72 * height),
             (-.72 * width, y, .711 + height), (.72 * width, y, .711 + height),
             (width + .0005, y, .71 + .72 * height)], .0011, materials["seam"], root)
    # Small dark nose window visible on the HUR specimen, without its internals.
    box("Nose optical housing", (0, -1.177, .70), (.074, .053, .068),
        materials["dark"], bevel=.009, parent=root)
    cylinder("Nose optical window", (0, -1.206, .70), (0, -1.21, .70),
             .017, materials["glass"], vertices=24, parent=root)


def _wing(side, materials, root):
    stations, fractions = WING_STATIONS, WING_FRACTIONS
    vertices = []
    for upper in (True, False):
        for x, lead, rear in stations:
            for fraction in fractions:
                bulge = math.sin(fraction * math.pi) ** .7
                z = .651 + (bulge * .031 if upper else -bulge * .015)
                vertices.append((side * x, lead + (rear - lead) * fraction, z))
    width, count = len(fractions), len(fractions) * len(stations)
    faces = []
    for offset in (0, count):
        for row in range(len(stations) - 1):
            for column in range(width - 1):
                a = offset + row * width + column
                faces.append((a, a + 1, a + width + 1, a + width))
    for row in range(len(stations) - 1):
        for column in (0, width - 1):
            a, b = row * width + column, (row + 1) * width + column
            faces.append((a, b, b + count, a + count))
    for row in (0, len(stations) - 1):
        for column in range(width - 1):
            a = row * width + column
            faces.append((a, a + 1, a + 1 + count, a + count))
    mesh(f"Clipped foam delta {side}", vertices, faces, materials["paint"],
         smooth=True, parent=root)
    # Flat black edge tape is a strong feature of the pale photographed example.
    for first, second in zip(stations, stations[1:]):
        x1, lead1, _ = first
        x2, lead2, _ = second
        points = [(x1, lead1), (x2, lead2), (x2, lead2 + .022), (x1, lead1 + .022)]
        _solid("Leading edge tape", [(side * x, y, _wing_height(x, y) + .0008)
               for x, y in points], materials["dark"], root,
               thickness=.0012, bevel=.0004)
    for y, length in [(-.31, .13), (-.06, .20), (.24, .22), (.63, .20)]:
        points = [(x, end) for x, end in [(.154, y - length / 2),
                  (.172, y - length / 2), (.172, y + length / 2), (.154, y + length / 2)]]
        _solid("Wing root tape", [(side * x, end, _wing_height(x, end) + .0008)
               for x, end in points], materials["dark"], root, thickness=.0012, bevel=.0004)
    # Simple external hinge line and patches, not a functional control assembly.
    tube("Trailing surface joint", [(side * x, .696, _wing_height(x, .696) + .0007)
         for x in (.35, .60, .94, 1.19, 1.20)], .0012, materials["seam"], root)
    for x in (.43, .73, 1.04):
        points = [(x - .011, .672), (x + .011, .672),
                  (x + .011, .730), (x - .011, .730)]
        _solid("Hinge tape patch", [(side * across, y, _wing_height(across, y) + .0008)
               for across, y in points], materials["dark"], root,
               thickness=.0012, bevel=.0004)
    box("Small upper wing cover", (side * .78, .43, .682), (.063, .085, .004),
        materials["dark"], bevel=.005, parent=root)
    tube("External visual linkage", [(side * .78, .46, .687),
         (side * .78, .71, .685)], .0017, materials["metal"], root)


def _fin(materials, root):
    _solid("Single centreline fin", [(0, .37, .813), (0, .70, 1.13),
           (0, .90, 1.13), (0, .89, .811)], materials["dark"], root,
           thickness=.012, axis=0, bevel=.003)
    for side in (-1, 1):
        cylinder("Centre fin brace", (side * .08, .54, .820),
                 (side * .008, .73, 1.04), .0032, materials["metal"], parent=root)
    tube("Fin trailing joint", [(0.007, .865, .84), (.007, .875, 1.105)],
         .0008, materials["seam"], root)


def _rear(materials, root):
    """Solid decorative forms suggest the exposed rear, with no internal systems."""
    box("Rear flat closure", (0, .881, .71), (.226, .016, .18),
        materials["dark"], bevel=.005, parent=root)
    cylinder("Decorative rear housing", (0, .89, .71), (0, 1.122, .71),
             .065, materials["metal"], vertices=24, radius2=.049, parent=root)
    for side in (-1, 1):
        box("Rear lateral silhouette", (side * .085, .98, .703),
            (.083, .091, .095), materials["dark"], bevel=.012, parent=root)
        for ridge in range(4):
            box("Rear shallow rib", (side * (.059 + ridge * .019), .98, .703),
                (.006, .096, .10), materials["metal"], bevel=.001, parent=root)
        cylinder("External canister silhouette", (side * .133, .931, .71),
                 (side * .133, 1.05, .71), .032, materials["metal"],
                 vertices=20, parent=root)
        cylinder("Closed external tube dressing", (side * .133, .97, .737),
                 (side * .151, .963, .824), .012, materials["metal"],
                 vertices=16, parent=root)
        cylinder("Dark tube end", (side * .151, .963, .824),
                 (side * .151, .963, .826), .0095, materials["dark"],
                 vertices=16, parent=root)


def _propeller(materials, root):
    pivot = bpy.data.objects.new("propeller", None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent = root
    pivot.location = (0, 1.133, .71)
    pivot["axis"] = "z"
    for sign in (-1, 1):
        outline = [(sign * x, 0, sign * z) for x, z in [
            (.014, -.015), (.12, -.025), (.24, -.013), (.315, .010),
            (.326, .031), (.30, .042), (.22, .035), (.11, .015), (.015, .014)]]
        blade = _solid("Wooden pusher blade", outline, materials["wood"], pivot,
                       thickness=.010, axis=1, bevel=.003)
        blade.rotation_euler.y = math.radians(-14)
    cylinder("Pusher hub", (0, -.016, 0), (0, .02, 0), .026,
             materials["metal"], vertices=24, parent=pivot)
    cylinder("Pusher hub cap", (0, .02, 0), (0, .032, 0), .010,
             materials["dark"], vertices=12, parent=pivot)
    return pivot


def build_gerbera(materials, root):
    """Build the visually documented 2024 white-foam baseline and pusher pivot."""
    _body(materials, root)
    for side in (-1, 1):
        _wing(side, materials, root)
    _fin(materials, root)
    _rear(materials, root)
    return {"propeller": _propeller(materials, root)}

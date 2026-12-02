"""Original exterior surface details for the Iranian reconnaissance studies."""

import math

from apache_primitives import cylinder, mesh


def wedge_pod(name, sections, material, root):
    """Artist-defined rounded-corner slab sections, without interior geometry."""
    profile = [(-.82, 0), (.82, 0), (1, .13), (1, .80),
               (.72, 1), (-.72, 1), (-1, .80), (-1, .13)]
    vertices = [(x * width, y, bottom + t * (top - bottom))
                for y, width, bottom, top in sections for x, t in profile]
    count = len(profile)
    faces = [tuple(reversed(range(count)))]
    for row in range(len(sections) - 1):
        faces.extend((row * count + i, row * count + (i + 1) % count,
                      (row + 1) * count + (i + 1) % count,
                      (row + 1) * count + i) for i in range(count))
    faces.append(tuple((len(sections) - 1) * count + i for i in range(count)))
    return mesh(name, vertices, faces, material, bevel=.035, parent=root)


def tyre(name, x, y, z, radius, width, mats, root):
    """Closed visual wheel with a recessed looking painted hub."""
    cylinder(name + ' rubber', (x - width / 2, y, z), (x + width / 2, y, z),
             radius, mats['rubber'], vertices=40, parent=root)
    cylinder(name + ' hub', (x - width * .505, y, z), (x + width * .505, y, z),
             radius * .51, mats['panel'], vertices=24, parent=root)
    cylinder(name + ' axle cap', (x - width * .515, y, z), (x + width * .515, y, z),
             radius * .19, mats['metal'], vertices=20, parent=root)


def striped_shell(name, sections, mats, root):
    """Ababil skin with split cap colours and a red forward display band."""
    count = 40
    vertices = [(width * math.cos(math.tau * i / count), y,
                 z + height * math.sin(math.tau * i / count))
                for y, width, z, height in sections for i in range(count)]
    faces, colours = [], []
    for row in range(len(sections) - 1):
        for i in range(count):
            faces.append((row * count + i, row * count + (i + 1) % count,
                          (row + 1) * count + (i + 1) % count,
                          (row + 1) * count + i))
            colours.append(int(i >= count // 2 or row == 2))
    for end in (0, len(sections) - 1):
        y, _, z, _ = sections[end]
        centre = len(vertices)
        vertices.append((0, y, z))
        for i in range(count):
            ring = (end * count + i, end * count + (i + 1) % count)
            faces.append((centre, *reversed(ring)) if end == 0 else (centre, *ring))
            colours.append(int(i >= count // 2))
    obj = mesh(name, vertices, faces, mats['paint'], smooth=True, parent=root)
    obj.data.materials.append(mats['marking_red'])
    for face, colour in zip(obj.data.polygons, colours):
        face.material_index = colour
    obj.modifiers.new('Soft exterior skin', 'SUBSURF').levels = 1
    return obj


def mohajer_vent(side, mats, root):
    points = []
    for i in range(32):
        a = math.tau * i / 32
        y, z = .43 + .085 * math.cos(a), 1.15 + .085 * math.sin(a)
        points.append((side * (.38 - .175 * (y - .30) + .0012), y, z))
    mesh('Mohajer flat dark side vent', points, [tuple(range(32))],
         mats['dark'], parent=root)


def fin_flash(name, side, points, material, root):
    """Flush painted-looking triangular marking on the single Ababil fin."""
    vertices = [(side * .0185, y, z) for y, z in points]
    return mesh(name, vertices, [tuple(range(len(vertices)))], material, parent=root)


def ababil_wing_flash(side, material, root):
    """Paint-like triangle tessellated along the curved upper wing surface."""
    corners = [(side * .17, .23), (side * .17, 1.18), (side * 1.52, 1.19)]
    stations = [(.08, .14, 1.12, .06), (.23, .20, 1.06, .06),
                (1.56, .74, .51, .045), (1.625, .80, .44, .025)]
    vertices, indices, faces, steps = [], {}, [], 16
    for i in range(steps + 1):
        for j in range(steps - i + 1):
            x, y = [sum(corners[k][d] * v / steps for k, v in
                        enumerate((steps - i - j, i, j))) for d in (0, 1)]
            for left, right in zip(stations, stations[1:]):
                if left[0] <= abs(x) <= right[0]:
                    a = (abs(x) - left[0]) / (right[0] - left[0])
                    leading, chord, thickness = [left[k] * (1 - a) + right[k] * a
                                                  for k in (1, 2, 3)]
                    break
            t = max(0, min(1, (y - leading) / chord))
            samples = [(1 - math.cos(math.pi * k / 16)) / 2 for k in range(17)]
            for low, high in zip(samples, samples[1:]):
                if low <= t <= high:
                    a = (t - low) / (high - low)
                    height = ((1 - a) * math.sin(math.pi * low) ** .65
                              + a * math.sin(math.pi * high) ** .65)
                    break
            z = .90 + thickness * .65 * height + .0015
            indices[i, j] = len(vertices)
            vertices.append((x, y, z))
    for i in range(steps):
        for j in range(steps - i):
            faces.append(tuple(indices[p] for p in ((i, j), (i + 1, j), (i, j + 1))))
            if i + j + 2 <= steps:
                faces.append(tuple(indices[p] for p in ((i + 1, j), (i + 1, j + 1), (i, j + 1))))
    return mesh('Ababil red wing-root sweep', vertices, faces, material,
                smooth=True, parent=root)


def round_seam(name, y, width, z, height, material, root):
    from apache_primitives import tube

    points = [(width * math.cos(math.tau * i / 48), y,
               z + height * math.sin(math.tau * i / 48)) for i in range(49)]
    tube(name, points, .0012, material, parent=root)

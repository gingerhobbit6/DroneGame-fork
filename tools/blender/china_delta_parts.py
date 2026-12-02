"""Small exterior-only art operations for the three Chinese delta-wing studies.

Profiles are drawn for appearance, with no engineering airfoil or internal parts.
Blender uses metres, nose -Y and Z up. Sources are in china-delta-research.md.
"""

import math

import bpy

from apache_primitives import cylinder, mesh, sphere, tube


def wing_point(x, fraction, spec, upper=True):
    """Return a point on a rounded, artist-defined display wing."""
    span, lead, tip_lead, rear, tip_rear, z, shoulder = spec
    ratio = x / span
    leading = lead + (tip_lead - lead) * ratio
    trailing = rear + (tip_rear - rear) * ratio
    y = leading + (trailing - leading) * fraction
    bulge = math.sin(math.pi * fraction) ** .7 * (.052 - .027 * ratio)
    blend = shoulder * math.exp(-(x / .23) ** 2)
    blend *= 1 - .8 * max(0, (fraction - .85) / .15)
    return y, z + (bulge + blend if upper else -bulge)


def wing_skin(side, spec, mats, root, prefix):
    span = spec[0]
    xs = sorted(set([.025, .08, .13, .19, .26, .34]
                    + [span * n for n in (.36, .50, .68, .84, .95, 1)]))
    fractions = [0, .025, .065, .13, .25, .42, .60, .77, .90, .97, 1]
    vertices = []
    for upper in (True, False):
        for x in xs:
            for t in fractions:
                y, z = wing_point(x, t, spec, upper)
                vertices.append((side * x, y, z))
    width, count = len(fractions), len(xs) * len(fractions)
    faces = []
    for layer in (0, count):
        for column in range(len(xs) - 1):
            for row in range(width - 1):
                a = layer + column * width + row
                face = (a, a + 1, a + width + 1, a + width)
                faces.append(face if layer == 0 else tuple(reversed(face)))
    for column in range(len(xs) - 1):
        a, b = column * width, (column + 1) * width
        faces.extend([(a, b, b + count, a + count),
                      (a + width - 1, a + width - 1 + count,
                       b + width - 1 + count, b + width - 1)])
    for column in (0, len(xs) - 1):
        for row in range(width - 1):
            a = column * width + row
            faces.append((a, a + 1, a + 1 + count, a + count))
    mesh(f"{prefix} wing {side}", vertices, faces, mats["paint"],
         smooth=True, parent=root)


def wing_seams(side, spec, mats, root, prefix, panels=True):
    span = spec[0]
    xs = [span * f for f in (.22, .35, .50, .67, .83, .97)]
    seam = [(side * x, *wing_point(x, .87, spec)) for x in xs]
    tube(f"{prefix} trailing hinge {side}",
         [(x, y, z + .001) for x, y, z in seam], .0012, mats["seam"], root)
    for x in (span * .23, span * .95):
        points = [(side * x, *wing_point(x, t, spec)) for t in (.87, .93, .995)]
        tube(f"{prefix} hinge end", [(x, y, z + .001) for x, y, z in points],
             .0009, mats["seam"], root)
    if not panels:
        return
    for middle in (.39, .69):
        outline = []
        for i in range(33):
            angle = i * math.tau / 32
            # Soft rectangular outlines, kept flush with the sampled skin.
            x = span * middle + .085 * math.copysign(abs(math.cos(angle)) ** .4,
                                                    math.cos(angle))
            t = .62 + .13 * math.copysign(abs(math.sin(angle)) ** .4,
                                        math.sin(angle))
            y, z = wing_point(x, t, spec)
            outline.append((side * x, y, z + .0008))
        tube(f"{prefix} closed wing panel", outline, .0007, mats["seam"], root)
        for point in outline[::8][:-1]:
            sphere(f"{prefix} shallow fastener", point, (.0025, .0025, .001),
                   mats["metal"], root, segments=8, rings=4)


def fin(side, x, outline, mats, root, prefix):
    """Thin solid fin from a photographed Y/Z silhouette."""
    n = len(outline)
    vertices = [(side * (x + thickness), y, z)
                for thickness in (-.006, .006) for y, z in outline]
    faces = [tuple(reversed(range(n))), tuple(range(n, n * 2))]
    faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    mesh(f"{prefix} tip fin {side}", vertices, faces, mats["paint"],
         bevel=.003, parent=root)


def ring(name, y, width, centre, height, mats, root, key="seam", radius=.001):
    points = [(width * math.cos(i * math.tau / 72), y,
               centre + height * math.sin(i * math.tau / 72)) for i in range(73)]
    tube(name, points, radius, mats[key], root)


def propeller(mats, root, y, z, radius=.42, key="panel", broad=False):
    pivot = bpy.data.objects.new("propeller", None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent = root
    pivot.location = (0, y, z)
    pivot["axis"] = "z"  # Blender Y becomes glTF Z.
    profile = [(-.035, .08), (-.09, .35), (-.075, .78), (-.025, 1),
               (.06, .99), (.12, .76), (.105, .35), (.04, .08)]
    for sign in (-1, 1):
        outline = [(sign * a * radius * (1.35 if broad else 1), sign * b * radius)
                   for a, b in profile]
        n = len(outline)
        vertices = [(x, depth, z0) for depth in (-.006, .006) for x, z0 in outline]
        faces = [tuple(reversed(range(n))), tuple(range(n, n * 2))]
        faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        blade = mesh("Two-blade pusher visual", vertices, faces, mats[key],
                     bevel=.003, smooth=True, parent=pivot)
        blade.rotation_euler.y = math.radians(73)
    cylinder("Propeller hub", (0, -.016, 0), (0, .040, 0), .045,
             mats["metal"], vertices=24, radius2=.029, parent=pivot)
    cylinder("Propeller end cap", (0, .040, 0), (0, .055, 0), .020,
             mats["dark"], vertices=16, parent=pivot)
    return pivot


def solid_motor_silhouette(mats, root, start, end, z, prefix):
    """Restrained solid shapes only, not a model of working machinery."""
    cylinder(f"{prefix} closed rear casing", (0, start, z), (0, end, z), .105,
             mats["metal"], vertices=24, radius2=.055, parent=root)
    middle = (start + end) / 2
    for side in (-1, 1):
        sphere(f"{prefix} outer rear lump", (side * .105, middle, z),
               (.09, .085, .09), mats["dark"], root, segments=16, rings=8)
        for offset in (-.045, -.015, .015, .045):
            cylinder(f"{prefix} decorative outer ridge",
                     (side * .09, middle + offset, z - .075),
                     (side * .09, middle + offset, z + .075), .014,
                     mats["metal"], vertices=8, parent=root)

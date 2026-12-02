"""Original exterior study of the exhibition-era, piston-powered Shahed-136.

Visual references: Qom, 16 May 2023 (Mohammadreza Jabbari/Tasnim), and
Kermanshah, 27 September 2023 (Behrouz Ahmadi/Fars), via Wikimedia Commons.
The profiles, seams and engine dressing are artistic approximations, not CAD
or mechanical drawings. Blender coordinates are metres, nose -Y and Z up.
"""

import math

import bpy

from apache_primitives import box, cylinder, mesh, sphere, tube


def shell(name, sections, material, parent, segments=48):
    """Smooth, closed display shell through elliptical artist-defined rings."""
    vertices = []
    for y, width, centre, height in sections:
        vertices.extend((width * math.cos(i * math.tau / segments), y,
                         centre + height * math.sin(i * math.tau / segments))
                        for i in range(segments))
    faces = [tuple(reversed(range(segments)))]
    for row in range(len(sections) - 1):
        for i in range(segments):
            j = (i + 1) % segments
            faces.append((row * segments + i, row * segments + j,
                          (row + 1) * segments + j, (row + 1) * segments + i))
    faces.append(tuple((len(sections) - 1) * segments + i for i in range(segments)))
    obj = mesh(name, vertices, faces, material, smooth=True, parent=parent)
    subdivision = obj.modifiers.new("Soft composite skin", "SUBSURF")
    subdivision.levels = 1
    return obj


def wing_surface(x, fraction, upper=True):
    """A rounded visual wing section; no engineering profile is represented."""
    lead, rear = -.98 + x * 1.37, 1.28
    y = lead + fraction * (rear - lead)
    thickness = .052 - x * .025
    bulge = math.sin(math.pi * fraction) ** .65 * thickness
    # Raise the inner upper skin into a soft shoulder. The contour fades into
    # the wing itself, avoiding an extra raised strip around the fuselage.
    shoulder = (.090 - .012 * max(0, y)) * math.exp(-(x / .235) ** 2)
    shoulder *= 1 - .75 * max(0, (fraction - .88) / .12)
    z = .705 + (bulge + shoulder if upper else -bulge)
    return y, z


def wing(side, materials, root):
    xs = [.06, .10, .14, .18, .23, .29, .36, .45, .60, .85, 1.05, 1.18, 1.245]
    fractions = [0, .02, .05, .10, .18, .30, .45, .62, .78, .90, .97, 1]
    vertices = []
    for upper in (True, False):
        for x in xs:
            for fraction in fractions:
                y, z = wing_surface(x, fraction, upper)
                vertices.append((side * x, y, z))
    count, width = len(xs) * len(fractions), len(fractions)
    faces = []
    for layer in (0, count):
        for column in range(len(xs) - 1):
            for row in range(width - 1):
                a = layer + column * width + row
                faces.append((a, a + 1, a + width + 1, a + width))
    for column in range(len(xs) - 1):
        a, b = column * width, (column + 1) * width
        faces.extend([(a, b, b + count, a + count),
                      (a + width - 1, b + width - 1,
                       b + width - 1 + count, a + width - 1 + count)])
    for column in (0, len(xs) - 1):
        for row in range(width - 1):
            a = column * width + row
            faces.append((a, a + 1, a + 1 + count, a + count))
    mesh(f"Delta wing {side}", vertices, faces, materials["paint"],
         smooth=True, parent=root)
    # Plain solid fittings visible beneath the leading edges in both the Qom
    # front photograph and the independent in-flight reference photograph.
    fitting_x = .82
    fitting_lead = wing_surface(fitting_x, 0)[0]
    cylinder(f"Slender leading-edge fitting {side}",
             (side * fitting_x, fitting_lead + .06, .690),
             (side * fitting_x, fitting_lead - .25, .673),
             .004, materials["paint"], vertices=12, parent=root)
    # Fine elevon seams visible in the rear-quarter exhibition photograph.
    seam = []
    for x in [.29, .45, .65, .85, 1.05, 1.20]:
        lead, rear = -.98 + x * 1.37, 1.28
        fraction = (1.04 - lead) / (rear - lead)
        _, z = wing_surface(x, fraction)
        seam.append((side * x, 1.04, z + .0008))
    tube(f"Elevon hinge {side}", seam, .0014, materials["seam"], root)
    for x in (.31, 1.18):
        tube(f"Elevon end seam {side} {x}",
             [(side * x, y, wing_surface(x, (y + .98 - x * 1.37)
               / (2.26 - x * 1.37))[1] + .001) for y in (1.04, 1.15, 1.27)],
             .0012, materials["seam"], root)
    # Sparse shallow panel outlines, interpreted from the photographed skin.
    for x in (.44, .89):
        outline = []
        for xx, fraction in [(x, .38), (x + .14, .43),
                             (x + .14, .67), (x, .67), (x, .38)]:
            y, z = wing_surface(xx, fraction)
            outline.append((side * xx, y, z + .001))
        tube(f"Wing inspection panel {side} {x}", outline, .0008,
             materials["seam"], root)
        for point in outline[:-1]:
            sphere("Recessed fastener", point, (.0027, .0027, .001),
                   materials["metal"], root, segments=8, rings=4)


def tip_fin(side, materials, root):
    # The 136 has fin area above AND below the wing, unlike the smaller 131.
    outline = [(.70, .70), (.90, 1.02), (1.32, 1.02),
               (1.36, .35), (1.05, .35), (.73, .60)]
    vertices = [(side * (1.245 + offset), y, z)
                for offset in (-.008, .008) for y, z in outline]
    n = len(outline)
    faces = [tuple(reversed(range(n))), tuple(range(n, n * 2))]
    faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    mesh(f"Upper and lower tip fin {side}", vertices, faces,
         materials["paint"], bevel=.004, parent=root)
    for y in (.86, 1.14):
        cylinder("Wingtip attachment", (side * 1.252, y, .71),
                 (side * 1.255, y, .71), .004, materials["metal"],
                 vertices=8, parent=root)


def fuselage(materials, root):
    shell("Rounded nose and central spine", [
        (-1.74, .018, .735, .020), (-1.73, .055, .735, .061),
        (-1.68, .100, .735, .111), (-1.59, .143, .735, .152),
        (-1.46, .172, .735, .181),
        (-1.30, .184, .735, .191), (-1.08, .188, .735, .196),
        (-.85, .185, .735, .190), (-.62, .179, .735, .181),
        (-.38, .167, .735, .166), (-.05, .153, .735, .145),
        (.28, .142, .735, .131), (.57, .138, .735, .126),
        (.87, .140, .735, .125), (1.08, .137, .735, .121),
        (1.18, .127, .735, .112), (1.22, .120, .735, .105),
    ], materials["paint"], root)
    # Dark joint around the nose is a strong visible feature of these examples.
    shell("Nose circumferential joint", [
        (-1.04, .189, .735, .197), (-1.035, .190, .735, .198),
        (-1.005, .190, .735, .198), (-1.000, .189, .735, .197),
    ], materials["dark"], root)
    for y, radius, height in [(-.64, .182, .185), (.54, .141, .130)]:
        points = [(radius * math.cos(i * math.tau / 80), y,
                   .735 + height * math.sin(i * math.tau / 80)) for i in range(81)]
        tube("Fine fuselage joint", points, .0011, materials["seam"], root)
    # A modest top hatch and its latch. No invented sensor ball or clear canopy.
    outline = [(-.065, .03, .872), (.065, .03, .872),
               (.065, .25, .862), (-.065, .25, .862), (-.065, .03, .872)]
    tube("Spine hatch seam", outline, .0011, materials["seam"], root)
    box("Hatch catch", (0, .245, .869), (.032, .012, .004),
        materials["panel"], bevel=.001, parent=root)
    for x in (-.19, .19):
        tube("Small lifting loop", [(x, -.27, .785), (x, -.27, .817),
             (x, -.225, .817), (x, -.225, .785)], .003, materials["metal"], root)


def rear_dressing(materials, root):
    """Solid, decorative shapes approximating the photographed exposed rear."""
    cylinder("Rear bulkhead", (0, 1.18, .735), (0, 1.23, .735),
             .132, materials["dark"], vertices=32, parent=root)
    box("Decorative pusher housing", (0, 1.39, .74), (.20, .28, .20),
        materials["metal"], bevel=.025, parent=root)
    for side in (-1, 1):
        for y in (1.30, 1.44):
            box("Dark cylinder silhouette", (side * .145, y, .74),
                (.14, .11, .13), materials["dark"], bevel=.012, parent=root)
            for ridge in range(6):
                box("Cooling ridge dressing", (side * (.09 + ridge * .021), y, .74),
                    (.009, .12, .14), materials["metal"], bevel=.002, parent=root)
        tube("External curved tube dressing", [(side * .16, 1.29, .80),
             (side * .18, 1.32, .89), (side * .10, 1.43, .92),
             (side * .075, 1.49, .87)], .013, materials["metal"], root)
        cylinder("Recess on pusher housing", (side * .1, 1.405, .84),
                 (side * .1, 1.405, .86), .027, materials["dark"], parent=root)
    cylinder("Pusher rear casing", (0, 1.47, .74), (0, 1.63, .74),
             .095, materials["metal"], vertices=32, radius2=.066, parent=root)
    for i in range(8):
        angle = i * math.tau / 8
        x, z = .073 * math.cos(angle), .74 + .073 * math.sin(angle)
        cylinder("Rear casing fastener", (x, 1.59, z), (x, 1.602, z),
                 .006, materials["dark"], vertices=8, parent=root)


def propeller(materials, root):
    pivot = bpy.data.objects.new("propeller", None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent = root
    pivot.location = (0, 1.67, .74)
    pivot["axis"] = "z"  # Blender Y becomes the longitudinal glTF Z axis.
    for sign in (-1, 1):
        # A solid visual blade with curved planform, no functional aero section.
        outline = [(sign * x, sign * z) for x, z in [
            (-.027, .045), (-.033, .13), (-.015, .25), (.017, .39),
            (.044, .46), (.071, .45), (.078, .36), (.059, .21), (.028, .07)]]
        n = len(outline)
        vertices = [(x, y, z) for y in (-.008, .008) for x, z in outline]
        faces = [tuple(reversed(range(n))), tuple(range(n, n * 2))]
        faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        blade = mesh("Pusher propeller blade", vertices, faces,
                     materials["panel"], bevel=.004, smooth=True, parent=pivot)
        blade.rotation_euler.y = math.radians(22)
    cylinder("Propeller hub", (0, -.02, 0), (0, .045, 0), .055,
             materials["metal"], vertices=32, radius2=.034, parent=pivot)
    cylinder("Propeller central cap", (0, .045, 0), (0, .062, 0), .018,
             materials["dark"], vertices=12, parent=pivot)
    return pivot


def build_shahed(materials, root):
    """Build an approximate Shahed-136 exhibition configuration and its pivot."""
    fuselage(materials, root)
    for side in (-1, 1):
        wing(side, materials, root)
        tip_fin(side, materials, root)
    rear_dressing(materials, root)
    return {"propeller": propeller(materials, root)}

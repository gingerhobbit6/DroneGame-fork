"""Closed, cosmetic exterior parts for the Boxer Skyranger visual study."""

import math

import bpy

from apache_primitives import box, cylinder, mesh, tube


def _outward_faces(verts, faces):
    """Keep closed authoring shells outward-facing before export consolidation."""
    volume = 0
    for face in faces:
        a = verts[face[0]]
        for i in range(1, len(face) - 1):
            b, c = verts[face[i]], verts[face[i + 1]]
            volume += sum(a[j] * (b[(j + 1) % 3] * c[(j + 2) % 3]
                          - b[(j + 2) % 3] * c[(j + 1) % 3]) for j in range(3))
    return [tuple(reversed(face)) for face in faces] if volume < 0 else faces


def section(name, sections, mat, root, bevel=.012):
    """Join matching polygon rings into a closed exterior shell."""
    count = len(sections[0])
    verts = [point for ring in sections for point in ring]
    faces = [tuple(reversed(range(count)))]
    for row in range(len(sections) - 1):
        for i in range(count):
            j = (i + 1) % count
            faces.append((row * count + i, row * count + j,
                          (row + 1) * count + j, (row + 1) * count + i))
    faces.append(tuple((len(sections) - 1) * count + i for i in range(count)))
    return mesh(name, verts, _outward_faces(verts, faces), mat, bevel=bevel, parent=root)


def flat_caps(obj):
    """A flat glass disc needs planar caps, with only the cylindrical rim smoothed."""
    for face in obj.data.polygons:
        if len(face.vertices) > 4:
            face.use_smooth = False
    return obj


def side_plate(name, x, thickness, outline, mat, root, bevel=.008):
    return section(name, [[(xx, y, z) for y, z in outline]
                          for xx in (x - thickness / 2, x + thickness / 2)],
                   mat, root, bevel)


def face_plate(name, points, depth, mat, root, bevel=.006):
    """A closed shallow panel, extruded along its supplied depth vector."""
    return section(name, [points, [tuple(p[i] + depth[i] for i in range(3))
                                  for p in points]], mat, root, bevel)


def bolt(name, point, normal, mat, root, radius=.014):
    end = tuple(point[i] + normal[i] * .008 for i in range(3))
    cylinder(name, point, end, radius, mat, vertices=8, parent=root)


def ring(name, profile, mat, root, segments=64):
    """Closed annular surface around X; used for tyre and plain steel rim."""
    verts = [(x, r * math.sin(i * math.tau / segments),
              r * math.cos(i * math.tau / segments))
             for x, r in profile for i in range(segments)]
    faces = []
    for row in range(len(profile)):
        nxt = (row + 1) % len(profile)
        for i in range(segments):
            j = (i + 1) % segments
            faces.append((row * segments + i, row * segments + j,
                          nxt * segments + j, nxt * segments + i))
    return mesh(name, verts, faces, mat, smooth=True, parent=root)


def _tread(mat, pivot):
    # Joined geometric tread blocks avoid hundreds of separate authoring objects.
    verts, faces = [], []
    for i in range(48):
        for lane in (-1, 0, 1):
            a = i * math.tau / 48 + abs(lane) * .032
            offset = len(verts)
            for radius in (.647, .670):
                for x, angle in [(lane * .165 - .072, a),
                                 (lane * .165 + .072, a + .018 * lane),
                                 (lane * .165 + .072, a + .084 + .018 * lane),
                                 (lane * .165 - .072, a + .084)]:
                    verts.append((x, radius * math.sin(angle), radius * math.cos(angle)))
            faces.extend(tuple(offset + n for n in face) for face in
                         [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
                          (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    mesh("Chunky all-terrain tyre tread", verts, faces, mat, parent=pivot)


def wheel(name, y, side, mats, root):
    pivot = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent = root
    pivot.location = (side * 1.205, y, .670)
    pivot["axis"] = "x"
    profile = [(-.275, .355), (-.278, .425), (-.262, .540),
               (-.225, .625), (-.175, .655), (.175, .655),
               (.225, .625), (.262, .540), (.278, .425),
               (.275, .355), (.245, .340), (-.245, .340)]
    ring("Rounded heavy tyre sidewall", profile, mats["rubber"], pivot)
    _tread(mats["rubber"], pivot)
    face = side * .279
    cylinder("Steel wheel shadow recess", (face - side * .02, 0, 0),
             (face, 0, 0), .365, mats["dark"], vertices=48, parent=pivot)
    ring("Painted steel rim edge", [(face, .347), (face + side * .006, .372),
         (face + side * .014, .372), (face + side * .018, .352),
         (face + side * .008, .335)], mats["metal"], pivot)
    cylinder("Plain olive wheel disc", (face, 0, 0), (face + side * .014, 0, 0),
             .331, mats["paint"], vertices=48, parent=pivot)
    cylinder("Low closed hub cap", (face + side * .014, 0, 0),
             (face + side * .028, 0, 0), .105, mats["panel"], vertices=32, parent=pivot)
    for count, radius, size in [(24, .350, .008), (10, .244, .012)]:
        for i in range(count):
            a = i * math.tau / count
            bolt("Visible wheel fixing", (face + side * .017,
                 radius * math.sin(a), radius * math.cos(a)),
                 (side, 0, 0), mats["metal"], pivot, size)
    for radius in (.435, .542):
        ring("Moulded sidewall ridge", [(face - side * .010, radius - .004),
             (face - side * .006, radius), (face - side * .010, radius + .004)],
             mats["rubber"], pivot)
    return pivot


def _lamp_material():
    mat = bpy.data.materials.new("Boxer clear reflector glass")
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (.49, .57, .57, 1)
    shader.inputs["Roughness"].default_value = .20
    shader.inputs["Metallic"].default_value = .32
    return mat


def lights(mats, root):
    clear = _lamp_material()
    for side in (-1, 1):
        box("Front rectangular lamp recess", (side * 1.18, -3.956, 1.397),
            (.43, .020, .185), mats["dark"], bevel=.016, parent=root)
        for dx in (-.095, .060):
            x = side * (1.18 + dx)
            cylinder("Round headlight rim", (x, -3.968, 1.405), (x, -3.975, 1.405),
                     .063, mats["metal"], vertices=32, parent=root)
            cylinder("Sealed headlight glass", (x, -3.977, 1.405), (x, -3.983, 1.405),
                     .049, clear, vertices=32, parent=root)
        box("Side amber marker surround", (side * 1.476, -3.30, 1.40),
            (.023, .205, .105), mats["dark"], bevel=.012, parent=root)
        box("Side amber marker glass", (side * 1.491, -3.30, 1.40),
            (.008, .145, .070), mats["warning"], bevel=.012, parent=root)
        for y in (-.22, 2.02):
            box("Small side amber marker", (side * 1.490, y, 1.58),
                (.010, .10, .045), mats["warning"], bevel=.005, parent=root)
        box("Rear lamp sealed casing", (side * 1.19, 3.910, 1.27),
            (.30, .040, .16), mats["dark"], bevel=.015, parent=root)
        for dx in (-.08, .08):
            cylinder("Rear red lens", (side * 1.19 + dx, 3.931, 1.27),
                     (side * 1.19 + dx, 3.944, 1.27), .047,
                     mats["marking_red"], vertices=24, parent=root)


def hull_furniture(mats, root):
    for side in (-1, 1):
        # Exposed tow eyes and handrails are closed cosmetic exterior shapes.
        cylinder("Front tow-eye anchor", (side * .88, -3.60, 1.05),
                 (side * .88, -3.90, 1.05), .065, mats["paint"], parent=root)
        points = [(side * .88 + .078 * math.sin(i * math.tau / 24),
                   -3.912, .92 + .105 * math.cos(i * math.tau / 24)) for i in range(25)]
        tube("Front visible towing eye", points, .018, mats["metal"], root)
        box("Rear flexible mud flap", (side * 1.22, 3.53, .62),
            (.47, .035, .72), mats["rubber"], bevel=.004, parent=root)
        tube("Rear upper grab rail", [(side * 1.10, 3.67, 2.40),
             (side * 1.10, 3.67, 2.59), (side * .68, 3.67, 2.59),
             (side * .68, 3.67, 2.40)], .025, mats["paint"], root)
    box("Rear closed ramp shadow", (0, 3.917, 1.46), (1.67, .035, 1.70),
        mats["seam"], bevel=.06, parent=root)
    box("Rear closed mission-module ramp", (0, 3.940, 1.46), (1.59, .028, 1.62),
        mats["panel"], bevel=.055, parent=root)
    for z in (.84, 1.20, 1.56):
        tube("Rear shallow step", [(-.31, 3.960, z), (-.31, 4.025, z),
             (.31, 4.025, z), (.31, 3.960, z)], .018, mats["metal"], root)
    for x in (-.69, .69):
        for z in (.85, 2.0):
            box("Rear external hinge cover", (x, 3.970, z), (.10, .035, .16),
                mats["paint"], bevel=.01, parent=root)

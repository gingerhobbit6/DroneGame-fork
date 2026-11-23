"""Original external Geran studies based on photographed 2024/2025 examples.

The Geran-2 keeps its piston pusher. The Geran-3 has a dorsal intake fairing
and an inert nozzle shape, with no propeller or internal systems. Fine seams,
fittings and the common family scale remain artistic approximations.
"""

import math
from pathlib import Path

import bpy

from apache_primitives import box, cylinder, label, mesh, sphere, tube
from shahed_airframe import build_shahed, fuselage, shell, tip_fin, wing, wing_surface


def remove_parts(root, prefixes):
    """Replace only named authoring pieces belonging to this new asset."""
    for obj in list(root.children_recursive):
        if any(obj.name.startswith(prefix) for prefix in prefixes):
            bpy.data.objects.remove(obj, do_unlink=True)


def top_point(x, y, lift=.001):
    lead, rear = wing_surface(abs(x), 0)[0], 1.28
    fraction = min(1, max(0, (y - lead) / (rear - lead)))
    return x, y, wing_surface(abs(x), fraction)[1] + lift


def access_panels(materials, root):
    # Closed outlines suggest the broad hatches seen in the recovered-airframe
    # photographs. Cut-open inspection photographs do not imply open flight skin.
    for side in (-1, 1):
        for centre_x, centre_y, half_x, half_y in [
            (.52, .41, .13, .19), (.91, .89, .12, .11),
        ]:
            points = []
            for i in range(33):
                angle = i * math.tau / 32
                x = centre_x + half_x * math.copysign(abs(math.cos(angle)) ** .35, math.cos(angle))
                y = centre_y + half_y * math.copysign(abs(math.sin(angle)) ** .35, math.sin(angle))
                points.append(top_point(side * x, y))
            tube("Rounded access-panel outline", points, .0011,
                 materials["seam"], root)
            for x_offset in (-.85, .85):
                for y_offset in (-.82, .82):
                    point = top_point(side * (centre_x + x_offset * half_x),
                                      centre_y + y_offset * half_y, .0018)
                    sphere("Access-panel fastener", point, (.003, .003, .001),
                           materials["metal"], root, segments=8, rings=4)


def rear_fittings(materials, root):
    # Four simple visible rods and dark boots. These are static decoration.
    for side in (-1, 1):
        for x in (.62, .72):
            start = top_point(side * x, .86, .015)
            end = top_point(side * x, 1.17, .012)
            sphere("Dark surface fitting", start, (.014, .032, .008),
                   materials["dark"], root, segments=12, rings=6)
            cylinder("Slender upper-surface fitting", start, end, .003,
                     materials["metal"], vertices=10, parent=root)
            box("Small fitting foot", end, (.016, .017, .005),
                materials["panel"], bevel=.001, parent=root)


def nose_joint(materials, root):
    remove_parts(root, ("Nose circumferential joint",))
    shell("Geran nose joint band", [
        (-1.045, .190, .735, .198), (-1.04, .191, .735, .199),
        (-.995, .191, .735, .199), (-.99, .190, .735, .198),
    ], materials["panel"], root)
    for i in range(12):
        angle = i * math.tau / 12
        point = (.192 * math.cos(angle), -1.017, .735 + .200 * math.sin(angle))
        sphere("Nose-joint fastener", point, (.0027, .0027, .0027),
               materials["metal"], root, segments=8, rings=4)


def identification(materials, root):
    # Model designation only, not a fabricated serial or claimed individual airframe.
    font_path = Path("C:/Windows/Fonts/arial.ttf")
    font = bpy.data.fonts.load(str(font_path)) if font_path.is_file() else None
    for side in (-1, 1):
        text = "ГЕРАНЬ-2" if font else "GERAN-2"
        obj = label("Geran-2 identification", text, (side * 1.255, 1.11, .47),
                    .048, materials["warning"],
                    (math.pi / 2, 0, side * math.pi / 2), root)
        if font:
            obj.data.font = font
        obj.data.extrude = .0001
        # Keep portable editable geometry rather than a dependency on a local
        # system font. Do not pack or redistribute the font file itself.
        curve = obj.data
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.convert(target="MESH")
        if curve.users == 0:
            bpy.data.curves.remove(curve)
    if font and font.users == 0:
        bpy.data.fonts.remove(font)


def build_geran2(materials, root):
    """Dark, propeller-powered Geran-2 exterior, without later special payloads."""
    pivots = build_shahed(materials, root)
    remove_parts(root, ("Small lifting loop", "Wing inspection panel", "Recessed fastener"))
    nose_joint(materials, root)
    access_panels(materials, root)
    rear_fittings(materials, root)
    identification(materials, root)
    return pivots


def arched_profile(y, width, base, height):
    points = [(width * math.cos(i * math.pi / 24), y,
               base + height * math.sin(i * math.pi / 24)) for i in range(25)]
    # A low skirt disappears into the spine/wing shoulder instead of leaving
    # a circular pod balanced on the fuselage.
    return points + [(-width * 1.15, y, base - .06),
                     (width * 1.15, y, base - .06)]


def dorsal_fairing(materials, root):
    # Only a shallow visible recess, closed by an opaque back. No intake duct,
    # turbine or other functional internals are represented.
    sections = [(.48, .150, .840, .190), (.52, .150, .840, .190),
                (.67, .148, .832, .190), (.85, .140, .810, .187),
                (1.03, .132, .770, .175), (1.18, .122, .725, .156)]
    loops = [arched_profile(*section) for section in sections]
    count = len(loops[0])
    vertices = [point for loop in loops for point in loop]
    faces = []
    for row in range(len(loops) - 1):
        for i in range(count):
            j = (i + 1) % count
            faces.append((row * count + i, row * count + j,
                          (row + 1) * count + j, (row + 1) * count + i))
    faces.append(tuple((len(loops) - 1) * count + i for i in range(count)))
    mesh("Blended dorsal fairing", vertices, faces, materials["paint"],
         smooth=True, parent=root)
    inner_front = arched_profile(.48, .131, .852, .157)
    inner_back = arched_profile(.525, .125, .853, .150)
    lip_vertices = loops[0] + inner_front + inner_back
    lip_faces = []
    for row in range(2):
        for i in range(count):
            j = (i + 1) % count
            lip_faces.append((row * count + i, row * count + j,
                              (row + 1) * count + j, (row + 1) * count + i))
    mesh("Shallow dorsal opening lip", lip_vertices, lip_faces,
         materials["panel"], smooth=True, parent=root)
    mesh("Opaque recessed opening back", inner_back,
         [tuple(reversed(range(count)))], materials["dark"], parent=root)


def outlet_rim(materials, root):
    vertices = []
    count = 48
    for y, radius in [(1.705, .102), (1.738, .102),
                      (1.738, .083), (1.705, .083)]:
        vertices.extend((radius * math.cos(i * math.tau / count), y,
                         .745 + radius * math.sin(i * math.tau / count))
                        for i in range(count))
    faces = []
    for ring in range(4):
        for i in range(count):
            j = (i + 1) % count
            faces.append((ring * count + i, ring * count + j,
                          ((ring + 1) % 4) * count + j,
                          ((ring + 1) % 4) * count + i))
    mesh("Inert outlet rim", vertices, faces, materials["metal"],
         smooth=True, parent=root)


def jet_exterior(materials, root):
    # Closed shells and a black rear disk, never a functional engine model.
    shell("Exposed rear nozzle casing", [
        (1.18, .148, .745, .148), (1.22, .151, .745, .151),
        (1.34, .145, .745, .145), (1.47, .130, .745, .130),
        (1.61, .111, .745, .111), (1.715, .102, .745, .102),
        (1.72, .102, .745, .102),
    ], materials["metal"], root)
    for y, radius in [(1.24, .152), (1.37, .143), (1.53, .124), (1.66, .109)]:
        points = [(radius * math.cos(i * math.tau / 48), y,
                   .745 + radius * math.sin(i * math.tau / 48)) for i in range(49)]
        tube("Exterior nozzle band", points, .003, materials["panel"], root)
    cylinder("Opaque outlet recess", (0, 1.721, .745), (0, 1.724, .745),
             .084, materials["dark"], vertices=48, parent=root)
    outlet_rim(materials, root)
    for side in (-1, 1):
        box("Rear fairing edge", (side * .155, 1.24, .75), (.027, .18, .16),
            materials["panel"], bevel=.006, parent=root)


def build_geran3(materials, root):
    """Early photographed Geran-3 jet configuration, distinct from Geran-4/5."""
    fuselage(materials, root)
    for side in (-1, 1):
        wing(side, materials, root)
        tip_fin(side, materials, root)
    remove_parts(root, ("Small lifting loop", "Wing inspection panel", "Recessed fastener"))
    nose_joint(materials, root)
    access_panels(materials, root)
    rear_fittings(materials, root)
    dorsal_fairing(materials, root)
    jet_exterior(materials, root)
    return {}

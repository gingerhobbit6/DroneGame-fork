"""Photographed microphone housings, acoustic arrays and parabolic station."""

import math

from apache_primitives import box, cylinder, mesh, sphere, tube
from equipment_observation_support import aperture, bolt, empty, faceplate, rig


def build_acoustic_s(materials, root):
    """NW0 photographed fabric-covered short drum and supporting U bracket."""
    head = rig(materials, root)
    felt = materials["rubber"].copy()
    felt.name = "NW0 grey weather fabric"
    felt.diffuse_color = (.28, .30, .30, 1)
    shader = felt.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = felt.diffuse_color
    shader.inputs["Roughness"].default_value = .97
    cylinder("Bracket mount", (0, 0, 0), (0, 0, .055), .027, materials["metal"], parent=head)
    box("NW0 bracket crossbar", (0, 0, .05), (.17, .045, .025), materials["dark"], .008, head)
    for side in (-1, 1):
        cylinder(f"U bracket {side}", (side * .075, 0, .05), (side * .123, 0, .17),
                 .012, materials["dark"], vertices=12, parent=head)
        cylinder(f"Bracket pivot {side}", (side * .11, 0, .17), (side * .135, 0, .17),
                 .018, materials["metal"], vertices=16, parent=head)
    cylinder("Fabric-covered microphone body", (0, 0, .12), (0, 0, .23), .115,
             felt, vertices=48, parent=head)
    for z in (.125, .215, .235):
        cylinder("Fabric reinforced rim", (0, 0, z), (0, 0, z + .012), .12,
                 felt, vertices=48, parent=head)
    for index in range(24):
        angle = math.tau * index / 24
        x, y = .115 * math.cos(angle), .115 * math.sin(angle)
        cylinder(f"Fabric fold {index}", (x, y, .145), (x * 1.02, y * 1.02, .208),
                 .0035, felt, vertices=6, parent=head)
    box("Rear retaining strap", (0, .116, .18), (.045, .009, .11), materials["dark"], .003, head)
    tube("NW0 external lead", [(.08, .08, .17), (.14, .1, .1), (.11, .08, -.06),
                              (.025, .03, 0)], .004, materials["rubber"], head)
    return {}


def build_acoustic(materials, root):
    """Discovair G2+ in the documented horizontal, hemispheric orientation."""
    head = rig(materials, root)
    panel = empty("discovair_array", head, (0, 0, .16))
    cylinder("Array mounting neck", (0, 0, 0), (0, 0, .045), .025,
             materials["dark"], vertices=24, parent=head)
    # Photograph-derived six-sided outline, rather than the old circular placeholder.
    outline = [(.3 * math.sin(math.tau * i / 6), .3 * math.cos(math.tau * i / 6)) for i in range(6)]
    faceplate("Hexagonal rear casting", outline, 0, .045, materials["panel"], panel)
    faceplate("Microphone face", [(x * .985, z * .985) for x, z in outline], -.008, .008,
              materials["paint"], panel)
    # Deterministic staggered microphone pattern. It is visual, not an acoustic design.
    for index in range(128):
        angle = index * 2.3999632297
        radius = .245 * math.sqrt((index + .5) / 128)
        x, z = radius * math.cos(angle), radius * math.sin(angle)
        if x * x + z * z < .0008:
            x += .035
        cylinder(f"Microphone port {index:03d}", (x, -.009, z), (x, -.011, z),
                 .0023, materials["dark"], vertices=8, parent=panel)
    aperture("Integrated optical camera", 0, -.012, 0, .016, materials, panel, .005)
    for x in (-.19, .19):
        for z in (-.1, .1):
            bolt("Array perimeter fastener", x, -.012, z, materials["metal"], panel, .0025)
    box("Rear electronics casting", (0, .064, 0), (.35, .04, .21), materials["paint"], .006, panel)
    for index in range(18):
        box(f"Rear cooling rib {index}", (-.165 + index * .0194, .095, 0),
            (.006, .024, .195), materials["paint"], .001, panel)
    box("Tripod coupling plate", (0, .12, 0), (.07, .025, .08), materials["dark"], .004, panel)
    cylinder("Data connector", (.12, .08, -.12), (.12, .105, -.12), .009,
             materials["metal"], parent=panel)
    # -Y becomes +Z: microphone face looks at the sky for the game's omni sensor.
    panel.rotation_euler.x = -math.pi / 2
    tube("Array cable", [(.12, .12, .08), (.16, .13, .03), (.04, .035, 0)],
         .004, materials["rubber"], head)
    return {}


def dish(name, parent, materials, radius, position, angle=0):
    assembly = empty(name, parent, position)
    assembly.rotation_euler.z = angle
    segments, rings = 48, 9
    vertices, faces = [(0, 0, 0)], []
    for row in range(1, rings + 1):
        r = radius * row / rings
        for col in range(segments):
            a = math.tau * col / segments
            vertices.append((r * math.cos(a), -.16 * (r / radius) ** 2, r * math.sin(a)))
    for col in range(segments):
        faces.append((0, 1 + col, 1 + (col + 1) % segments))
    for row in range(rings - 1):
        start = 1 + row * segments
        for col in range(segments):
            nxt = (col + 1) % segments
            faces.append((start + col, start + segments + col, start + segments + nxt, start + nxt))
    surface = mesh(f"{name} acoustic reflector", vertices, faces, materials["paint"], smooth=True, parent=assembly)
    solidify = surface.modifiers.new("Reflector skin thickness", "SOLIDIFY")
    solidify.thickness = .005
    lip = [(radius * math.cos(math.tau * i / segments), -.16,
            radius * math.sin(math.tau * i / segments)) for i in range(segments + 1)]
    tube(f"{name} rolled rim", lip, .008, materials["metal"], assembly)
    sphere(f"{name} weatherproof centre", (0, -.033, 0), (.065, .04, .065),
           materials["panel"], assembly)
    cylinder(f"{name} rear bracket", (0, .01, 0), (0, .13, 0), .03,
             materials["metal"], parent=assembly)
    for azimuth in (0, math.tau / 3, math.tau * 2 / 3):
        cylinder(f"{name} rear brace", (0, .08, 0),
                 (radius * .8 * math.cos(azimuth), -.09, radius * .8 * math.sin(azimuth)),
                 .008, materials["metal"], vertices=8, parent=assembly)
    return assembly


def build_acoustic_l(materials, root):
    """Paired parabolic station based on ZVOOK's supplied catalogue photograph."""
    head = rig(materials, root, 1.5)
    cylinder("Station equipment pole", (0, .2, -.34), (0, .2, .97), .024,
             materials["metal"], vertices=16, parent=head)
    dish("Upper listening dish", head, materials, .32, (0, 0, .57))
    dish("Lower listening dish", head, materials, .27, (0, .07, -.05), math.radians(95))
    cylinder("Upper dish pole coupler", (0, .12, .57), (0, .2, .57), .026,
             materials["metal"], vertices=16, parent=head)
    cylinder("Lower dish angled pole coupler", (-.13, .059, -.05), (0, .2, -.05), .026,
             materials["metal"], vertices=16, parent=head)
    box("Weatherproof processing enclosure", (0, .18, 1.0), (.28, .14, .21),
        materials["panel"], .012, head)
    for z in (-.23, .4, .78):
        box("Pole retaining strap", (0, .2, z), (.075, .07, .018), materials["rubber"], .002, head)
    for x in (-.12, .12):
        for z in (.915, 1.085):
            bolt("Enclosure corner screw", x, .104, z, materials["metal"], head)
    tube("Station cable harness", [(0, .09, .94), (-.06, .23, .65), (-.04, .24, .23),
                                  (-.05, .24, -.2), (0, .23, -.31)],
         .006, materials["rubber"], head)
    return {}

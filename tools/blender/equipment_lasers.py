"""Photograph-led DragonFire and Iron Beam exterior display assemblies.

Only closed optical housings are depicted. Base pallets, scale and concealed
rear surfaces are representative. No laser internals or functional mechanisms.
"""

import math

from apache_primitives import box, cylinder, mesh, tube
from equipment_interceptors import equipment


def _glass(m, name, colour):
    material = m["lens"].copy()
    material.name = name
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*colour, 1)
    material.diffuse_color = (*colour, 1)
    return material


def _aperture(m, parent, x, y, z, radius, glass):
    cylinder("Opaque optical shroud", (x, y + .18, z), (x, y, z),
             radius, m["panel"], 48, parent=parent)
    cylinder("Dark aperture rim", (x, y - .007, z), (x, y - .025, z),
             radius * .91, m["dark"], 48, parent=parent)
    cylinder("Reflective closed optical window", (x, y - .026, z), (x, y - .029, z),
             radius * .81, glass, 48, parent=parent)
    for index in range(12):
        a = index * math.tau / 12
        dx, dz = radius * .95 * math.cos(a), radius * .95 * math.sin(a)
        cylinder("Aperture rim fastener", (x + dx, y - .009, z + dz),
                 (x + dx, y - .015, z + dz), .009 if radius > .2 else .005,
                 m["metal"], 8, parent=parent)


def _pallet(m, support, width, depth, cabinet_height):
    box("Skid pallet", (0, 0, .14), (width, depth, .16), m["metal"], .025, support)
    for x in (-width * .38, width * .38):
        box("Pallet longitudinal skid", (x, 0, .045), (.16, depth + .12, .09),
            m["dark"], .012, support)
    box("Closed equipment cabinet", (0, .05, .23 + cabinet_height / 2),
        (width * .74, depth * .75, cabinet_height), m["paint"], .025, support)
    for x in (-width * .18, width * .18):
        box("Cabinet service panel", (x, -depth * .375 - .004, .23 + cabinet_height / 2),
            (width * .32, .014, cabinet_height * .82), m["panel"], .008, support)
        box("Cabinet recessed handle", (x + .10, -depth * .375 - .015, .23 + cabinet_height * .53),
            (.025, .012, .09), m["dark"], .006, support)
    for side in (-1, 1):
        for y in (-depth * .36, depth * .36):
            cylinder("Pallet lifting eye", (side * width * .48, y, .22),
                     (side * width * .48, y, .26), .025, m["metal"], 16, parent=support)


def build_laser(m, root):
    support, head = equipment(root, 1.18)
    _pallet(m, support, 2.25, 1.75, .70)
    cylinder("DragonFire azimuth collar", (0, 0, .92), (0, 0, 1.18),
             .31, m["panel"], 48, parent=support)
    cylinder("DragonFire upper turntable", (0, 0, 0), (0, 0, .15),
             .33, m["paint"], 48, parent=head)
    # The MOD image has an asymmetric twin-aperture white assembly, not one gun-like tube.
    box("DragonFire cross body", (0, .09, .66), (1.73, .87, .78), m["paint"], .10, head)
    box("Central lower cradle", (0, .04, .25), (.60, .54, .24), m["panel"], .06, head)
    for side in (-1, 1):
        cylinder("Side trunnion cover", (side * .82, .09, .64),
                 (side * .93, .09, .64), .27, m["panel"], 40, parent=head)
    amber = _glass(m, "DragonFire amber window", (.34, .14, .012))
    green = _glass(m, "DragonFire green window", (.018, .23, .075))
    _aperture(m, head, -.48, -.46, .65, .36, amber)
    _aperture(m, head, .52, -.44, .40, .235, green)
    box("Black upper camera bezel", (.54, -.365, .91), (.34, .045, .19),
        m["dark"], .018, head)
    for x in (.46, .62):
        box("Dark camera window", (x, -.393, .91), (.125, .012, .14), m["glass"], .008, head)
    for x in (-.69, .28):
        for index in range(5):
            box("Shallow upper ventilation slot", (x + index * .035, -.36, 1.02),
                (.015, .018, .05), m["seam"], .002, head)
    box("Central raised cover strip", (0, -.36, .73), (.10, .04, .70), m["panel"], .012, head)
    for x in (-.70, .70):
        tube("Exterior protected loom", [(x, .30, .45), (x, .49, .72),
                                         (x * .5, .51, 1.08), (0, .39, 1.08)],
             .022, m["rubber"], head)
    return {}


def _hood(m, head):
    # Angular tan protective hood around the tall rear housing in Rafael's photograph.
    outline = [(-.59, .13), (-.59, 1.36), (-.48, 1.50), (.48, 1.50),
               (.59, 1.36), (.59, .13)]
    verts = [(x, y, z) for y in (.12, .75) for x, z in outline]
    faces = [(i, i + 1, i + 7, i + 6) for i in range(5)]
    shell = mesh("Iron Beam raised protective hood", verts, faces, m["paint"], .025, parent=head)
    mod = shell.modifiers.new("Closed hood thickness", "SOLIDIFY")
    mod.thickness = .035


def build_laser_l(m, root):
    support, head = equipment(root, 1.3)
    _pallet(m, support, 2.5, 2.15, .78)
    cylinder("Iron Beam pedestal", (0, .06, 1.0), (0, .06, 1.3),
             .34, m["panel"], 48, parent=support)
    cylinder("Iron Beam azimuth ring", (0, .06, 0), (0, .06, .17),
             .43, m["dark"], 48, parent=head)
    for side in (-1, 1):
        box("Iron Beam yoke arm", (side * .66, .12, .50), (.22, .57, .88), m["paint"], .07, head)
        cylinder("Yoke pivot cover", (side * .63, .10, .77), (side * .80, .10, .77),
                 .19, m["panel"], 40, parent=head)
    box("Iron Beam closed optical body", (0, .22, .77), (1.10, .94, .93), m["panel"], .12, head)
    _hood(m, head)
    glass = _glass(m, "Iron Beam blue green optic", (.025, .20, .18))
    _aperture(m, head, .10, -.49, .69, .40, glass)
    _aperture(m, head, -.26, -.29, 1.22, .145, m["lens"])
    box("Dark ribbed upper face", (0, -.265, 1.34), (.82, .024, .20), m["dark"], .025, head)
    for x in (-.33, -.22, -.11, 0, .11, .22, .33):
        box("Upper face rib", (x, -.28, 1.34), (.011, .012, .16), m["carbon"], .002, head)
    box("Closed lower service cover", (0, -.29, .20), (.73, .035, .18), m["metal"], .02, head)
    for x in (-.28, .28):
        cylinder("Lower cover fastener", (x, -.31, .20), (x, -.32, .20),
                 .014, m["dark"], 10, parent=head)
    return {}

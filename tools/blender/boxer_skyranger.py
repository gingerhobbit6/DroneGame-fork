"""Boxer Skyranger 30, original exterior study of the 2025 manufacturer imagery.

Metres; nose -Y, up Z, tyres meet Z=0. All equipment is closed and static.
Only the eight wheel meshes rotate, around their local X axes.
"""

from apache_primitives import box, cylinder, tube
from boxer_parts import bolt, face_plate, flat_caps, hull_furniture, lights, section, side_plate, wheel


AXLES = (-2.45, -.83, 1.17, 2.73)


def _hull(mats, root):
    section("Closed angular lower hull", [
        [(-.82, -3.32, .51), (.82, -3.32, .51), (.97, -3.32, 1.52), (-.97, -3.32, 1.52)],
        [(-.87, 3.82, .51), (.87, 3.82, .51), (1.02, 3.82, 1.65), (-1.02, 3.82, 1.65)],
    ], mats["panel"], root)
    face_plate("Broad inclined front glacis", [(-1.45, -3.94, 1.52), (1.45, -3.94, 1.52),
               (1.44, -.34, 2.345), (-1.44, -.34, 2.345)], (0, 0, -.08), mats["paint"], root)
    face_plate("Sloped lower nose", [(-1.44, -3.94, 1.52), (1.44, -3.94, 1.52),
               (.84, -3.32, .53), (-.84, -3.32, .53)], (0, .075, 0), mats["paint"], root)
    box("Closed rear mission module", (0, 1.79, 1.995), (2.86, 4.30, .81),
        mats["paint"], bevel=.045, parent=root)
    for side in (-1, 1):
        bottom = [(-3.94, 1.32), (-3.50, .88)]
        for y in AXLES:
            bottom += [(y - .74, .88), (y - .44, 1.49),
                       (y + .44, 1.49), (y + .74, .88)]
        bottom += [(3.88, .91)]
        outline = bottom + [(3.91, 1.69), (-.34, 1.69), (-3.94, 1.54)]
        side_plate("Angular wheel-arch armour", side * 1.445, .085,
                   outline, mats["paint"], root)
        for y in AXLES:
            tube("Wheel-arch dark edge", [(side * 1.490, y - .74, .88),
                 (side * 1.490, y - .44, 1.49), (side * 1.490, y + .44, 1.49),
                 (side * 1.490, y + .74, .88)], .015, mats["seam"], root)
        side_plate("Drive-module upper triangular side", side * 1.438, .060,
                   [(-3.94, 1.53), (-.34, 2.345), (-.34, 1.68)], mats["paint"], root)
        # The characteristic removable mission-module side has broad bolted slabs.
        for start, end in [(-.28, 1.50), (1.54, 3.88)]:
            side_plate("Mission-module side armour slab", side * 1.468, .038,
                       [(start, 1.71), (end, 1.71), (end, 2.39), (start, 2.39)],
                       mats["panel"], root)
            for y in (start + .13, (start + end) / 2, end - .13):
                for z in (1.84, 2.26):
                    cylinder("Broad side-panel retaining cap", (side * 1.491, y, z),
                             (side * 1.501, y, z), .033, mats["paint"], vertices=16, parent=root)
        for y in (-3.35, -2.92, -1.78, -.18, .24, 1.91, 3.57):
            bolt("Lower side-panel fastening", (side * 1.490, y, 1.60),
                 (side, 0, 0), mats["metal"], root)
        # Two fitted shallow access-cover hinges, rather than arbitrary extra boxes.
        for z in (1.96, 2.20):
            box("Side access-panel hinge cover", (side * 1.503, .13, z),
                (.018, .16, .047), mats["paint"], bevel=.006, parent=root)
    _upper_deck(mats, root)
    lights(mats, root)
    hull_furniture(mats, root)


def _deck_z(y):
    return 1.52 + (y + 3.94) * (.825 / 3.60)


def _upper_deck(mats, root):
    # All panels sit on the incline; there is no horizontal floating hatch layer.
    for x, y, width, length in [(-.55, -1.35, .79, .75),
                               (.66, -2.43, .89, .83), (-.62, -2.60, .65, .58)]:
        outline = [(x - width / 2, y - length / 2, _deck_z(y - length / 2) + .009),
                   (x + width / 2, y - length / 2, _deck_z(y - length / 2) + .009),
                   (x + width / 2, y + length / 2, _deck_z(y + length / 2) + .009),
                   (x - width / 2, y + length / 2, _deck_z(y + length / 2) + .009)]
        face_plate("Closed glacis service hatch", outline, (0, 0, .018), mats["panel"], root)
        for xx in (x - width * .38, x + width * .38):
            for yy in (y - length * .35, y + length * .35):
                bolt("Glacis hatch fastener", (xx, yy, _deck_z(yy) + .029),
                     (0, -.22, 1), mats["metal"], root, .012)
        tube("Hatch low grab handle", [(x - .10, y, _deck_z(y) + .03),
             (x - .10, y, _deck_z(y) + .067), (x + .10, y, _deck_z(y) + .067),
             (x + .10, y, _deck_z(y) + .03)], .012, mats["paint"], root)
    for x in (-.83, -.55, -.27):
        box("Driver periscope protective hood", (x, -.88, 2.29), (.245, .22, .13),
            mats["paint"], bevel=.012, parent=root)
        box("Driver narrow vision glass", (x, -.996, 2.29), (.205, .016, .063),
            mats["glass"], bevel=.003, parent=root)
    # Shallow covered engine ventilation strip, visible in the factory side photo.
    for side in (-1, 1):
        points = [(side * 1.477, -1.98, 1.83), (side * 1.477, -.58, 2.15),
                  (side * 1.477, -.58, 1.97), (side * 1.477, -1.98, 1.65)]
        face_plate("Closed dark side louvre backing", points, (side * .008, 0, 0),
                   mats["dark"], root)
        for i in range(8):
            y = -1.91 + i * .174
            z = 1.744 + (y + 1.91) * .229
            cover = box("Angled side louvre cover", (side * 1.490, y, z),
                        (.020, .149, .150), mats["metal"], bevel=.008, parent=root)
            cover.rotation_euler.x = .225
        for y in (-3.48, -2.83, -2.03, -.48):
            for x in (.15, 1.22):
                bolt("Glacis surface fixing", (side * x, y, _deck_z(y) + .012),
                     (0, -.22, 1), mats["paint"], root, .021)
    box("Rear roof service hatch", (0, 3.23, 2.409), (.95, .84, .024),
        mats["panel"], bevel=.025, parent=root)
    for x in (-.34, .34):
        tube("Rear hatch low handle", [(x, 3.10, 2.425), (x, 3.10, 2.47),
             (x, 3.32, 2.47), (x, 3.32, 2.425)], .014, mats["paint"], root)


def _turret_shell(mats, root):
    # One concave outline retains the closed front recess without coplanar overlaps.
    outline = [(-.28, -.77), (-.48, -.99), (-1.03, -.99), (-1.30, -.56),
               (-1.28, 2.05), (-1.05, 2.30), (1.05, 2.30), (1.28, 2.05),
               (1.30, -.56), (1.03, -.99), (.48, -.99), (.28, -.77),
               (.28, .05), (-.28, .05)]
    rings = []
    for z, scale in [(2.48, .88), (2.69, 1), (2.88, 1)]:
        rings.append([(x * scale, .95 + (y - .95) * scale, z) for x, y in outline])
    rings.append([(x * .91 + ((.0261 if x > 0 else -.0261) if y < .1 else 0),
                   y + .11 if y < .1 else .95 + (y - .95) * .91, 3.12)
                  for x, y in outline])
    return section("Continuous faceted turret exterior", rings, mats["paint"], root)


def _turret(mats, root):
    cylinder("Closed turret lower collar", (0, .80, 2.398), (0, .80, 2.49),
             .90, mats["seam"], vertices=64, parent=root)
    _turret_shell(mats, root)
    for side in (-1, 1):
        # The broad flush faces, not a protruding dish, establish the radar silhouette.
        points = [(side * .52, -1.045, 2.72), (side * 1.00, -1.045, 2.72),
                  (side * .956, -.951, 3.057), (side * .52, -.951, 3.057)]
        face_plate("Front radar-panel closed backing", points, (0, .080, 0), mats["seam"], root)
        points = [(side * .545, -1.0412, 2.748), (side * .971, -1.0412, 2.748),
                  (side * .930, -.9625, 3.030), (side * .545, -.9625, 3.030)]
        face_plate("Closed front radar-panel face", points, (0, .008, 0), mats["panel"], root)
        for y in (.48, .94, 1.48, 1.94):
            for z in (2.69, 2.86):
                bolt("Turret shell visible fastening", (side * 1.287, y, z),
                     (side, 0, 0), mats["paint"], root, .013)
        box("Turret side closed ventilation recess", (side * 1.287, 1.45, 2.78),
            (.018, .23, .13), mats["dark"], bevel=.012, parent=root)
        for z in (2.735, 2.765, 2.795, 2.825):
            box("Vent shallow cover bar", (side * 1.299, 1.45, z), (.012, .21, .009),
                mats["panel"], bevel=.002, parent=root)
    box("Closed central gun-well shadow", (0, -.30, 2.77), (.53, 1.47, .29),
        mats["dark"], bevel=.025, parent=root)
    box("Rear radar-panel perimeter", (0, 2.305, 2.84), (1.03, .022, .33),
        mats["seam"], bevel=.025, parent=root)
    box("Closed rear radar-panel face", (0, 2.320, 2.84), (.97, .018, .28),
        mats["panel"], bevel=.018, parent=root)
    _barrel(mats, root)
    _optics(mats, root)


def _barrel(mats, root):
    # A static capped artist's shell. No bore, ammunition, feed or internal geometry.
    rings = []
    for y, width, height, z in [(.12, .20, .21, 2.91), (-.62, .17, .18, 3.02),
                              (-2.58, .055, .073, 3.31)]:
        rings.append([(-width, y, z - height), (width, y, z - height),
                      (width, y, z + height), (-width, y, z + height)])
    section("Long tapered angular barrel shroud", rings, mats["panel"], root, .008)
    cylinder("Capped muzzle exterior", (0, -2.58, 3.31), (0, -2.85, 3.35),
             .064, mats["metal"], vertices=32, parent=root)
    flat_caps(cylinder("Closed dark muzzle face", (0, -2.851, 3.350), (0, -2.856, 3.351),
                       .040, mats["dark"], vertices=32, parent=root))
    for side in (-1, 1):
        cylinder("Covered exterior shroud attachment", (side * .205, .05, 2.91),
                 (side * .224, .05, 2.91), .12, mats["metal"], vertices=32, parent=root)


def _optics(mats, root):
    glass = mats["glass"].copy()
    glass.name = "Boxer flat optical windows"
    glass.diffuse_color = (.015, .028, .032, 1)
    shader = glass.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (.015, .028, .032, 1)
    shader.inputs["Roughness"].default_value = .18
    shader.inputs["Metallic"].default_value = .10
    cylinder("Optical-head closed pedestal", (0, 1.38, 3.112), (0, 1.38, 3.31),
             .155, mats["panel"], vertices=32, radius2=.12, parent=root)
    for x in (-.10, .10):
        box("Optical-head exterior fork", (x, 1.38, 3.40), (.067, .16, .27),
            mats["paint"], bevel=.018, parent=root)
    outline = [(-.42, 3.43), (-.42, 3.82), (-.29, 3.95), (.29, 3.95),
               (.42, 3.82), (.42, 3.43), (.13, 3.43), (.13, 3.60),
               (-.13, 3.60), (-.13, 3.43)]
    section("Faceted optical-head closed casing", [[(x, y, z) for x, z in outline]
            for y in (1.14, 1.62)], mats["paint"], root, .012)
    for x, z, radius in [(-.245, 3.77, .086), (-.245, 3.55, .073), (.245, 3.66, .105)]:
        flat_caps(cylinder("Optical window dark gasket", (x, 1.141, z), (x, 1.126, z),
                           radius, mats["dark"], vertices=40, parent=root))
        flat_caps(cylinder("Sealed flat optical glass", (x, 1.125, z), (x, 1.122, z),
                           radius * .76, glass, vertices=40, parent=root))
    for x, y, height in [(-.89, 1.90, .25), (.92, 1.92, .43)]:
        cylinder("Short aerial base", (x, y, 3.07), (x, y, 3.17),
                 .043, mats["dark"], vertices=20, parent=root)
        cylinder("Short closed aerial exterior", (x, y, 3.16), (x, y, 3.16 + height),
                 .014, mats["panel"], vertices=16, radius2=.009, parent=root)


def build_skyranger(mats, root):
    """Return eight local-X wheel pivots for the nonfunctional game exterior."""
    root["reference_configuration"] = "Boxer Skyranger 30, 2025 manufacturer exterior study"
    root["scale_basis"] = "Published 7.93 m hull length and 2.99 m width; minor exterior fittings approximate"
    _hull(mats, root)
    _turret(mats, root)
    return {f"wheel_{i}{label}": wheel(f"wheel_{i}{label}", y, side, mats, root)
            for i, y in enumerate(AXLES, 1) for label, side in (("l", -1), ("r", 1))}

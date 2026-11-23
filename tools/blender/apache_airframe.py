"""Apache-inspired airframe, hand-authored from public visual references.

Dimensions are approximate art measurements, not an engineering reproduction.
Blender coordinates: X lateral, Y aft, Z up; origin at the ground beneath the mast.
"""

import math

from apache_primitives import box, cylinder, label, loft, mesh, plate, sphere, tube


def build_airframe(mats, root):
    paint, panel, edge = mats["paint"], mats["panel"], mats["edge"]
    dark, metal = mats["dark"], mats["metal"]
    sections = [
        (-4.85, .38, 1.75, .32), (-4.2, .6, 1.72, .51),
        (-3, .69, 1.65, .59), (-1.3, .77, 1.74, .76),
        (.25, .83, 1.8, .85), (1.7, .77, 1.87, .71),
        (2.9, .55, 1.98, .48), (3.4, .37, 2.04, .33),
    ]
    # Flat armour sides and a chamfered belly replace the first pass's rounded canoe.
    cross = [(-1, -.45), (-.73, -1), (.73, -1), (1, -.45),
             (1, .5), (.65, 1), (-.65, 1), (-1, .5)]
    verts = [(x * width, y, z + height * h) for y, width, z, height in sections for x, h in cross]
    faces = [tuple(reversed(range(8))), tuple(range((len(sections) - 1) * 8, len(sections) * 8))]
    faces += [(j * 8 + i, j * 8 + (i + 1) % 8, (j + 1) * 8 + (i + 1) % 8, (j + 1) * 8 + i)
              for j in range(len(sections) - 1) for i in range(8)]
    mesh("Slab-sided armoured fuselage", verts, faces, paint, bevel=.045, parent=root)
    loft("Tapered tail boom", [
        (2.5, .53, 2.03, .42), (3.5, .43, 2.05, .34),
        (5.4, .31, 1.57, .29), (7.3, .23, 1.18, .25),
        (8.55, .19, 1.42, .2), (9.05, .11, 1.54, .14),
    ], paint, root, segments=16)
    box("Transmission fairing", (0, .05, 2.9), (1.0, 1.8, .4), panel, .12, root)
    for side in [-1, 1]:
        # Side avionics bays give the Longbow its characteristic broad shoulders.
        fairing = loft("Broad avionics cheek fairing", [(-3.7, .17, 1.62, .27),
                       (-2.6, .25, 1.6, .35), (-1.3, .36, 1.59, .4),
                       (.6, .38, 1.66, .45), (1.9, .25, 1.74, .35)], paint, root, 8)
        fairing.location.x = side * .74
        box("Avionics access panel", (side * 1.11, -.22, 1.73), (.014, 1.84, .38), panel, .035, root)
        for y in [-.93, -.55, -.17, .21, .59]:
            for z in [1.57, 1.9]:
                cylinder("Panel fastener", (side * 1.12, y, z), (side * 1.128, y, z), .012, metal, 8, parent=root)
        build_engine(side, mats, root)
        outline = [(side * .88, -.85, 1.88), (side * 2.75, -.44, 1.65),
                   (side * 2.69, .49, 1.62), (side * .82, .64, 1.75)]
        plate("Stub wing", outline, .115, paint, root)
        tube("Wing leading edge", [outline[0], outline[1]], .025, edge, root)
        box("Wing tip fairing", (side * 2.72, .01, 1.68), (.13, .82, .14), panel, .06, root)
        sphere("Position lamp", (side * 2.8, -.26, 1.71), (.045, .09, .035), mats["red" if side < 0 else "green"], root)
        for y in [-3.4, -2.85, -1.9, -1.22]:
            tube("Crew access step", [(side * .7, y, 1.72), (side * .94, y, 1.57),
                                      (side * .94, y + .23, 1.57), (side * .7, y + .23, 1.72)], .023, metal, root)
        # Recessed long side seams and the row of removable lower armour panels.
        tube("Lower fuselage seam", [(side * .55, -4.0, 1.37), (side * .69, -2.8, 1.24),
                                      (side * .79, -1.25, 1.29)], .012, dark, root)
        for y in [-3.2, -2.75, -2.3, -1.85]:
            tube("Armour joint", [(side * .72, y, 1.43), (side * .72, y, 1.72)], .008, dark, root)
        # Small hand holds, inspection latches and service markings.
        for y in [.1, .8, 1.45]:
            box("Engine latch", (side * 1.16, y, 2.67), (.025, .10, .045), metal, .008, root)
        rotation = (math.pi / 2, 0, side * math.pi / 2)
        label("Service stencil", "NO STEP", (side * 1.12, .4, 1.76), .075, mats["stencil"], rotation, root)
        label("Tail identifier", "SG 064", (side * .29, 6.15, 1.47), .14, mats["stencil"], rotation, root)
    build_canopy(mats, root)
    build_tail(mats, root)
    for x in [-.33, .33]:
        cylinder("Forward antenna", (x, -4.25, 2.05), (x, -4.68, 2.45), .011, dark, 8, parent=root)
    tube("Dorsal aerial", [(0, 3.1, 2.46), (0, 3.45, 3.4)], .014, dark, root)
    box("Belly navigation housing", (0, 1.4, 1.12), (.32, .52, .18), panel, .06, root)
    sphere("Dorsal beacon", (0, 1.76, 2.67), (.07, .1, .07), mats["red"], root)


def build_engine(side, mats, root):
    x = side * 1.0
    obj = loft("Engine nacelle", [
        (-1.05, .36, 2.5, .34), (-.62, .43, 2.52, .43),
        (.65, .43, 2.53, .43), (1.6, .36, 2.49, .34),
        (2.18, .32, 2.45, .27),
    ], mats["paint"], root, segments=24)
    obj.location.x = x
    for face in obj.data.polygons[1:-1]:
        face.use_smooth = True
    cylinder("Intake rim", (x, -1.07, 2.5), (x, -.98, 2.5), .32, mats["panel"], 32, parent=root)
    cylinder("Recessed intake", (x, -1.08, 2.5), (x, -1.09, 2.5), .277, mats["dark"], 32, parent=root)
    sphere("Intake centre fairing", (x, -1.11, 2.5), (.13, .13, .13), mats["dark"], root)
    # The photographed E-model has a large angular, upturned exhaust suppressor.
    profile = [(1.35, 2.28), (2.28, 2.23), (2.66, 3.04), (1.84, 2.97)]
    verts = [(x + side_x * .39, y, z) for side_x in [-1, 1] for y, z in profile]
    mesh("Upturned exhaust housing", verts, [(0, 3, 2, 1), (4, 5, 6, 7),
         (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)], mats["paint"], bevel=.055, parent=root)
    mesh("Upturned exhaust dark aperture", [(x - .31, 1.91, 2.99), (x + .31, 1.91, 2.99),
         (x + .31, 2.59, 3.047), (x - .31, 2.59, 3.047)], [(0, 1, 2, 3)], mats["dark"], parent=root)
    for k in range(6):
        tube("Exhaust outlet louvre", [(x - .3, 1.97 + k * .1, 3.0 + k * .008),
             (x + .3, 1.97 + k * .1, 3.0 + k * .008)], .013, mats["panel"], root)
    for side_x in [-1, 1]:
        cylinder("Exhaust side inspection port", (x + side_x * .398, 2.0, 2.58),
                 (x + side_x * .407, 2.0, 2.58), .105, mats["panel"], 20, parent=root)
    for y in [-.55, .25, 1.1]:
        points = [(x + math.cos(t) * .437, y, 2.52 + math.sin(t) * .437)
                  for t in [k * math.pi / 12 for k in range(13)]]
        tube("Nacelle panel seam", points, .009, mats["dark"], root)
    for i in range(9):
        box("Cooling vent", (x + side * .399, .6 + i * .09, 2.58), (.015, .038, .23), mats["dark"], .008, root)


def build_canopy(mats, root):
    # y, width at sill, width at roof, sill height, roof height.
    stations = [(-4.18, .48, .35, 2.14, 2.41), (-3.48, .60, .46, 2.14, 2.83),
                (-2.62, .65, .49, 2.23, 2.91), (-2.18, .66, .51, 2.28, 3.12),
                (-1.12, .65, .51, 2.34, 3.18), (-.68, .61, .48, 2.35, 2.86)]
    glass, frame = mats["glass"], mats["panel"]
    for side in [-1, 1]:
        sill = [(side * w, y, z) for y, w, _, z, _ in stations]
        roof = [(side * w, y, z) for y, _, w, _, z in stations]
        tube("Canopy sill", sill, .037, frame, root)
        tube("Canopy upper rail", roof, .032, frame, root)
        for i in range(len(stations) - 1):
            points = [sill[i], sill[i + 1], roof[i + 1], roof[i]]
            mesh("Cockpit side glazing", points, [(0, 1, 2, 3)], glass if i in [0, 1, 3] else frame, parent=root)
            tube("Canopy frame upright", [sill[i], roof[i]], .039, frame, root)
        tube("Rear cockpit frame", [sill[-1], roof[-1]], .036, frame, root)
        for y, z in [(-3.12, 2.17), (-1.56, 2.34)]:
            box("Door handle", (side * .665, y, z), (.04, .17, .035), mats["metal"], .012, root)
        # Hinges and restrained rivets make the canopy read as manufactured metal.
        for i in [1, 3]:
            _, w, _, z, _ = stations[i]
            cylinder("Canopy hinge", (side * w, stations[i][0] - .1, z),
                     (side * w, stations[i][0] + .1, z), .025, mats["edge"], 10, parent=root)
        for i in range(12):
            y = -3.62 + i * .21
            z = 2.04 + (y + 3.65) * .085
            sphere("Canopy fastener", (side * .657, y, z), (.013, .013, .013), mats["metal"], root, 8, 4)
    for i in range(len(stations) - 1):
        y0, _, w0, _, z0 = stations[i]
        y1, _, w1, _, z1 = stations[i + 1]
        verts = [(-w0, y0, z0), (w0, y0, z0), (w1, y1, z1), (-w1, y1, z1)]
        mesh("Canopy roof glazing", verts, [(0, 1, 2, 3)], glass if i in [0, 1, 3] else frame, parent=root)
        tube("Canopy cross frame", [verts[0], verts[1]], .032, frame, root)
    y, w, wt, z, zt = stations[0]
    mesh("Forward windscreen", [(-w, y, z), (w, y, z), (wt, y, zt), (-wt, y, zt)], [(0, 1, 2, 3)], glass, parent=root)
    # A simple actual interior is visible through the tinted glazing.
    for y, z in [(-3.12, 2.0), (-1.55, 2.18)]:
        box("Seat cushion", (0, y, z), (.45, .43, .12), mats["rubber"], .07, root)
        box("Seat back", (0, y + .23, z + .3), (.46, .12, .57), mats["dark"], .08, root)
        box("Head rest", (0, y + .23, z + .62), (.26, .16, .2), mats["rubber"], .055, root)
        box("Instrument console", (0, y - .45, z + .21), (.62, .27, .22), mats["dark"], .035, root)
        for x in [-.17, .17]:
            box("Cockpit display", (x, y - .305, z + .25), (.19, .013, .12), mats["lens"], .005, root)
        tube("Seat harness", [(-.17, y + .15, z + .52), (-.12, y -.05, z + .08),
                              (.12, y -.05, z + .08), (.17, y + .15, z + .52)], .025, mats["edge"], root)


def build_tail(mats, root):
    outline = [(7.55, 1.15), (7.28, 3.65), (8.0, 3.64), (8.96, 1.45)]
    verts = [(side * .075, y, z) for side in [-1, 1] for y, z in outline]
    mesh("Swept vertical stabiliser", verts,
         [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5),
          (2, 3, 7, 6), (3, 0, 4, 7)], mats["paint"], bevel=.025, parent=root)
    for side in [-1, 1]:
        plate("Horizontal stabiliser", [(0, 7.2, 1.21), (side * 1.65, 7.58, 1.27),
                                         (side * 1.48, 8.35, 1.27), (0, 8.0, 1.21)], .075, mats["paint"], root)
        tube("Stabiliser edge", [(0, 7.2, 1.25), (side * 1.65, 7.58, 1.31)], .015, mats["edge"], root)
    for y, w, z, h in [(3.6, .42, 2.02, .34), (5.5, .31, 1.55, .29), (7.3, .23, 1.18, .25)]:
        points = [(w * math.cos(k * math.tau / 20), y, z + h * math.sin(k * math.tau / 20)) for k in range(21)]
        tube("Tail service joint", points, .007, mats["dark"], root)
    tube("Tail aerial", [(0, 7.48, 3.64), (0, 7.48, 4.52)], .009, mats["dark"], root)

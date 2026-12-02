"""German-pattern Gepard exterior, referenced to KNDS and Rainer Lippert photos.

Original closed game artwork. All tracks, turret and equipment remain static.
Metres, nose -Y, Z up. Geometry is visual approximation, not surveyed CAD.
"""
from apache_primitives import box, cylinder, sphere, tube
from gepard_parts import camouflage, polygon_prism, rounded_panel, side_prism, tracks


def _hull(mats, root):
    side_prism("Gepard sloped lower hull",
               [(-3.33, .45), (-3.54, 1.20), (-2.45, 1.73),
                (2.97, 1.73), (3.54, 1.42), (3.26, .45)], 1.32, mats["paint"], root)
    for side in (-1, 1):
        x = side * 1.44
        side_prism("Gepard fender sections", [(-3.46, 1.19), (-3.18, 1.59),
                   (3.4, 1.59), (3.52, 1.28)], .30, mats["paint"], root).location.x = x
        for y in (-1.8, -.78, .32, 1.40):
            box("Gepard side stowage compartment", (side * 1.45, y, 1.69),
                (.46, .92, .24), mats["paint"], bevel=.025, parent=root)
            for yy in (y - .30, y + .30):
                box("Compartment exterior latch", (side * 1.69, yy, 1.72),
                    (.025, .045, .07), mats["metal"], bevel=.004, parent=root)
        box("Rear engine ventilation backing", (side * 1.674, 2.66, 1.66),
            (.015, 1.2, .51), mats["dark"], bevel=.012, parent=root)
        for z in (1.46, 1.53, 1.60, 1.67, 1.74, 1.81, 1.88):
            box("Rear engine grille louvre", (side * 1.69, 2.66, z),
                (.045, 1.23, .027), mats["panel"], bevel=.005, parent=root)
        cylinder("Front driving lamp housing", (side * 1.03, -3.18, 1.51),
                 (side * 1.03, -3.25, 1.51), .105, mats["dark"], vertices=28, parent=root)
        cylinder("Front driving lamp glass", (side * 1.03, -3.256, 1.51),
                 (side * 1.03, -3.264, 1.51), .078, mats["glass"], vertices=28, parent=root)
        tube("Lamp protective hoop", [(side * 1.17, -3.21, 1.42),
             (side * 1.17, -3.21, 1.67), (side * .89, -3.21, 1.67),
             (side * .89, -3.21, 1.42)], .014, mats["metal"], parent=root)
        cylinder("Front tow eye backing", (side * .68, -3.38, 1.23),
                 (side * .68, -3.45, 1.23), .075, mats["metal"], vertices=24, parent=root)
        box("Rear red marker", (side * 1.02, 3.52, 1.27),
            (.14, .025, .11), mats["marking_red"], bevel=.015, parent=root)
        tube("Rear external rail", [(side * 1.12, 3.47, 1.44),
             (side * 1.12, 3.61, 1.62), (side * .75, 3.61, 1.62)],
             .02, mats["metal"], parent=root)
    box("Driver hatch", (.45, -2.32, 1.76), (.73, .63, .06), mats["panel"],
        bevel=.06, parent=root)
    for x in (.19, .45, .71):
        box("Driver periscope frame", (x, -2.59, 1.81), (.19, .15, .10),
            mats["panel"], bevel=.018, parent=root)
        box("Driver periscope face", (x, -2.67, 1.83), (.14, .012, .056),
            mats["glass"], bevel=.007, parent=root)
    for x in (-.73, -.20, .33, .86):
        box("Engine deck grille", (x, 2.48, 1.76), (.41, 1.48, .035),
            mats["dark"], bevel=.01, parent=root)
        for y in (1.88, 2.04, 2.20, 2.36, 2.52, 2.68, 2.84, 3.0):
            box("Engine deck slat", (x, y, 1.784), (.43, .025, .017),
                mats["panel"], bevel=.003, parent=root)


def _turret(mats, root):
    cylinder("Turret closed base ring", (0, -.3, 1.73), (0, -.3, 1.94),
             1.18, mats["panel"], vertices=48, parent=root)
    outline = [(-.77, -1.76), (.77, -1.76), (1.12, -1.35), (1.13, .57),
               (.83, .97), (-.83, .97), (-1.13, .57), (-1.12, -1.35)]
    polygon_prism("Gepard faceted turret", outline, 1.93, 3.17, mats["paint"], root, taper=.9)
    cylinder("Front tracking radome collar", (0, -1.70, 2.72),
             (0, -1.94, 2.72), .46, mats["panel"], vertices=40, parent=root)
    sphere("Closed tracking radome", (0, -1.97, 2.72), (.41, .23, .41), mats["dark"],
           root, segments=40, rings=20)
    box("Optical upper housing", (0, -1.35, 3.21), (.69, .50, .22),
        mats["panel"], bevel=.07, parent=root)
    for x in (-.19, .19):
        cylinder("Roof optical face", (x, -1.59, 3.22), (x, -1.61, 3.22),
                 .09, mats["glass"], vertices=32, parent=root)
    for side in (-1, 1):
        cylinder("Closed roof hatch", (side * .52, .14, 3.17),
                 (side * .52, .14, 3.23), .29, mats["panel"], vertices=40, parent=root)
        tube("Hatch handle", [(side * .52 - .10, .14, 3.24),
             (side * .52 - .10, .14, 3.29), (side * .52 + .10, .14, 3.29),
             (side * .52 + .10, .14, 3.24)], .014, mats["metal"], parent=root)
        cylinder("Cosmetic aerial base", (side * .81, .42, 3.12),
                 (side * .81, .42, 3.27), .045, mats["panel"], vertices=20, parent=root)
        cylinder("Cosmetic aerial", (side * .81, .42, 3.27),
                 (side * .84, .48, 4.25), .007, mats["dark"], vertices=8, parent=root)
        tube("Turret handrail", [(side * 1.02, -.95, 2.82),
             (side * 1.10, -.95, 2.89), (side * 1.10, .12, 2.89),
             (side * 1.02, .12, 2.82)], .018, mats["metal"], parent=root)
        cylinder("External gun cradle cover", (side * 1.01, -.7, 2.7),
                 (side * 1.45, -.7, 2.7), .37, mats["panel"], vertices=32, parent=root)
        box("Gepard outer side equipment cover", (side * 1.54, -.40, 2.68),
            (.57, 1.10, .48), mats["paint"], bevel=.07, parent=root)
        start, end = (side * 1.43, -1.15, 2.83), (side * 1.43, -4.08, 3.06)
        cylinder("Cosmetic closed barrel exterior", start, end, .049,
                 mats["dark"], vertices=24, radius2=.035, parent=root)
        cylinder("External barrel jacket", start, (side * 1.43, -2.30, 2.92),
                 .084, mats["metal"], vertices=24, radius2=.062, parent=root)
        cylinder("Closed muzzle exterior", (side * 1.43, -3.86, 3.043),
                 (side * 1.43, -4.13, 3.064), .073, mats["metal"], vertices=20, parent=root)
        cylinder("Opaque muzzle cap", (side * 1.43, -4.132, 3.064),
                 (side * 1.43, -4.138, 3.064), .049, mats["dark"], vertices=20, parent=root)
        for y in (-3.91, -4.01):
            box("Muzzle side recess illustration", (side * 1.50, y, 3.05),
                (.006, .059, .043), mats["dark"], bevel=.008, parent=root)
    cylinder("Closed search radar support", (0, .76, 3.06),
             (0, .89, 3.63), .12, mats["panel"], vertices=24, parent=root)
    dish = rounded_panel("Rounded search radar housing", (0, .91, 3.78),
                         (1.52, .16, .72), .16, mats["panel"], root)
    dish.rotation_euler.x = -.14
    face = rounded_panel("Search radar dark face", (0, .815, 3.79),
                         (1.36, .035, .58), .13, mats["dark"], root)
    face.rotation_euler.x = -.14


def build_gepard(mats, root):
    camouflage(mats)
    tracks(mats, root)
    _hull(mats, root)
    _turret(mats, root)
    # Flat end faces prevent shallow optical discs and wheels shading as domes.
    for part in root.children_recursive:
        if part.type == "MESH":
            for face in part.data.polygons:
                if len(face.vertices) > 4:
                    face.use_smooth = False
    return {}

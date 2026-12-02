"""Closed HX60 cab artwork, based on Army photographs of the 6-tonne SV.

Metres, nose -Y and up Z. All glazing and recesses are opaque surface details.
The plain closed roof has no weapon mount or equipment attachment interface.
"""

from apache_primitives import box, cylinder, tube
from skysabre_parts import side_solid, surface


def _disc(name, x, y, z, radius, material, root):
    obj = cylinder(name, (x, y + .008, z), (x, y - .008, z), radius,
                   material, vertices=24, parent=root)
    for face in obj.data.polygons:
        if len(face.vertices) > 4:
            face.use_smooth = False


def _shell(mats, root):
    side_solid("HX60 closed cab shell", [(-3.58, 1.23), (-3.58, 1.96),
               (-3.54, 2.67), (-3.43, 2.78), (-1.49, 2.78), (-1.43, 2.68),
               (-1.43, 1.50), (-1.89, 1.28)], 0, 2.34, mats["paint"], root, .035)
    side_solid("HX60 closed under-cab cover", [(-3.50, 1.50), (-1.45, 1.50),
               (-1.45, .96), (-3.26, .96), (-3.50, 1.14)],
               0, 1.70, mats["dark"], root, .025)
    side_solid("HX60 angular roof cover", [(-3.41, 2.77), (-3.31, 3.08),
               (-1.70, 3.08), (-1.58, 2.77)], 0, 2.16, mats["panel"], root, .025)
    box("HX60 closed roof hatch", (.48, -2.02, 3.09), (.53, .52, .04),
        mats["paint"], bevel=.02, parent=root)
    box("HX60 roof front plain panel", (0, -3.354, 2.94), (.32, .025, .115),
        mats["dark"], bevel=.008, parent=root)


def _glazing(mats, root):
    for side in (-1, 1):
        left, right = sorted((side * .045, side * 1.09))
        surface("HX60 split windscreen seal", [(left, -3.607, 1.94),
                (right, -3.607, 1.94), (right, -3.572, 2.65),
                (left, -3.572, 2.65)], mats["rubber"], root)
        surface("HX60 opaque windscreen", [(left + .035, -3.612, 1.975),
                (right - .035, -3.612, 1.975), (right - .035, -3.578, 2.615),
                (left + .035, -3.578, 2.615)], mats["glass"], root)
        tube("HX60 windscreen wiper arm", [(side * .12, -3.63, 1.93),
             (side * .42, -3.63, 2.20), (side * .67, -3.61, 2.40)],
             .011, mats["dark"], root)
        tube("HX60 windscreen wiper blade", [(side * .41, -3.63, 2.13),
             (side * .81, -3.61, 2.56)], .013, mats["rubber"], root)
        x = side * 1.178
        outline = [(-3.47, 1.37), (-3.46, 2.67), (-1.55, 2.67),
                   (-1.55, 1.55), (-1.94, 1.32)]
        side_solid("HX60 door closed seam", outline, x, .012,
                   mats["seam"], root, .009)
        side_solid("HX60 door exterior", [(-3.43, 1.40), (-3.42, 2.63),
                   (-1.60, 2.63), (-1.60, 1.58), (-1.96, 1.36)],
                   x + side * .009, .012, mats["paint"], root, .018)
        side_solid("HX60 side window seal", [(-3.34, 1.94), (-3.34, 2.57),
                   (-2.13, 2.57), (-2.13, 1.94)], x + side * .020, .014,
                   mats["rubber"], root, .035)
        side_solid("HX60 opaque side window", [(-3.30, 1.98), (-3.30, 2.53),
                   (-2.17, 2.53), (-2.17, 1.98)], x + side * .030, .009,
                   mats["glass"], root, .027)
        box("HX60 sliding window divider", (x + side * .039, -2.64, 2.255),
            (.014, .021, .56), mats["rubber"], bevel=.003, parent=root)
        box("HX60 door handle", (x + side * .035, -2.12, 1.82), (.045, .21, .05),
            mats["dark"], bevel=.014, parent=root)
        for z in (1.55, 1.81):
            box("HX60 door hinge", (x + side * .029, -3.42, z), (.035, .07, .05),
                mats["panel"], bevel=.005, parent=root)
        for z in (1.55, 1.68):
            box("HX60 door shallow pressed rib", (x + side * .024, -2.72, z),
                (.018, .85, .024), mats["panel"], bevel=.009, parent=root)


def _mirrors_and_steps(mats, root):
    for side in (-1, 1):
        tube("HX60 upper mirror arm", [(side * 1.15, -3.37, 2.63),
             (side * 1.49, -3.56, 2.68), (side * 1.52, -3.62, 2.54)],
             .019, mats["dark"], root)
        tube("HX60 lower mirror arm", [(side * 1.16, -3.49, 1.95),
             (side * 1.52, -3.62, 1.95), (side * 1.52, -3.62, 2.54)],
             .016, mats["dark"], root)
        box("HX60 main mirror housing", (side * 1.52, -3.62, 2.27), (.19, .10, .49),
            mats["dark"], bevel=.035, parent=root)
        box("HX60 main mirror face", (side * 1.52, -3.562, 2.27), (.155, .008, .42),
            mats["glass"], bevel=.025, parent=root)
        box("HX60 upper small mirror", (side * 1.52, -3.60, 2.61), (.17, .10, .16),
            mats["dark"], bevel=.03, parent=root)
        for y, z, depth in ((-3.35, .68, .32), (-3.18, .96, .26)):
            box("HX60 open-sided exterior step", (side * 1.16, y, z),
                (.27, depth, .055), mats["metal"], bevel=.008, parent=root)
            for offset in (-.07, 0, .07):
                box("HX60 step grip strip", (side * 1.16, y + offset, z + .032),
                    (.23, .015, .007), mats["dark"], bevel=.001, parent=root)
        tube("HX60 fixed lower step bracket", [(side * 1.10, -3.49, 1.23),
             (side * 1.10, -3.49, .68), (side * 1.10, -3.20, .68)],
             .018, mats["dark"], root)


def _front(mats, root):
    box("HX60 broad plain front panel", (0, -3.614, 1.70), (2.29, .045, .39),
        mats["panel"], bevel=.02, parent=root)
    box("HX60 lower panel seam", (0, -3.646, 1.48), (1.78, .018, .025),
        mats["dark"], bevel=.005, parent=root)
    box("HX60 blank registration plate", (0, -3.649, 1.64), (.48, .015, .11),
        mats["dark"], bevel=.006, parent=root)
    box("HX60 front bumper beam", (0, -3.74, 1.20), (2.48, .22, .19),
        mats["panel"], bevel=.025, parent=root)
    side_solid("HX60 angled lower bumper", [(-3.84, 1.11), (-3.65, .83),
               (-3.30, .64), (-3.19, .78)], 0, 2.12, mats["paint"], root, .02)
    for side in (-1, 1):
        box("HX60 front lamp housing", (side * 1.045, -3.64, 1.57), (.28, .07, .27),
            mats["dark"], bevel=.018, parent=root)
        box("HX60 amber front indicator", (side * 1.10, -3.682, 1.61), (.13, .018, .17),
            mats["warning"], bevel=.014, parent=root)
        _disc("HX60 main lamp", side * .97, -3.687, 1.55, .056, mats["foam"], root)
        for x, z in ((.87, 1.19), (1.06, 1.19)):
            _disc("HX60 bumper lamp surround", side * x, -3.86, z, .057,
                  mats["dark"], root)
            _disc("HX60 bumper lamp face", side * x, -3.873, z, .038,
                  mats["foam"], root)
        tube("HX60 closed towing-loop silhouette", [(side * .70, -3.83, 1.12),
             (side * .70, -3.98, .95), (side * .70, -3.80, .88),
             (side * .70, -3.79, 1.08)], .025, mats["dark"], root)


def build_cab(mats, root):
    _shell(mats, root)
    _glazing(mats, root)
    _mirrors_and_steps(mats, root)
    _front(mats, root)

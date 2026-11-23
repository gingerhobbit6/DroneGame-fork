"""Photograph-led Patria 6x6 unarmed transport exterior for the game.

Original approximate surfaces in metres, nose -Y and Z up. Manufacturer nominal
dimensions set the hull scale; fittings vary by customer. No functional internals.
Sources and visible compromises are recorded in output/vehicles/patria-research.md.
"""

from apache_primitives import box, cylinder, mesh, tube
from patria_parts import handle, lamp, panel, wheel, wheel_arch


def _hull(mats, root):
    # y, lower width/height, shoulder width/height, roof width/height.
    sections = [(-3.70, 1.03, 1.03, 1.28, 1.56, 1.25, 1.76),
                (-3.28, 1.11, 1.33, 1.39, 1.65, 1.29, 2.00),
                (-2.90, 1.40, 1.35, 1.40, 1.61, 1.24, 2.50),
                (-1.55, 1.40, 1.35, 1.40, 1.61, 1.24, 2.50),
                (-1.28, 1.40, 1.35, 1.40, 2.22, 1.22, 2.50),
                (2.99, 1.40, 1.35, 1.40, 2.22, 1.22, 2.50),
                (3.65, 1.31, 1.35, 1.31, 2.07, 1.13, 2.32)]
    vertices = []
    for y, low_w, low_z, mid_w, mid_z, top_w, top_z in sections:
        vertices += [(top_w, y, top_z), (-top_w, y, top_z),
                     (-mid_w, y, mid_z), (-low_w, y, low_z),
                     (low_w, y, low_z), (mid_w, y, mid_z)]
    faces = [tuple(reversed(range(6)))]
    for row in range(len(sections) - 1):
        faces += [(row * 6 + i, row * 6 + (i + 1) % 6,
                   (row + 1) * 6 + (i + 1) % 6, (row + 1) * 6 + i)
                  for i in range(6)]
    faces.append(tuple((len(sections) - 1) * 6 + i for i in range(6)))
    mesh('Angular transport hull', vertices, faces, mats['paint'], bevel=.018, parent=root)
    lower = [(-.83, -3.15, .53), (.83, -3.15, .53), (.88, 3.40, .53), (-.88, 3.40, .53),
             (-1.10, -3.48, 1.36), (1.10, -3.48, 1.36), (1.10, 3.62, 1.36), (-1.10, 3.62, 1.36)]
    mesh('Lower hull', lower, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
                             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
         mats['seam'], bevel=.025, parent=root)


def _cab(mats, root):
    def front(x, y, offset=0):
        return (x, y - offset, 2.00 + (y + 3.28) * (.50 / .38) + offset * .76)

    # The very narrow centre division preserves the broad photographic windscreen.
    for side in (-1, 1):
        outline = [(side * .015, -3.245), (side * 1.13, -3.245),
                   (side * 1.08, -2.956), (side * .015, -2.956)]
        panel('Front glazing surround', [front(x, y, .009) for x, y in outline],
              .018, mats['dark'], root, (0, -.8, .6))
        inset = [(side * .035, -3.229), (side * 1.095, -3.229),
                 (side * 1.05, -2.975), (side * .035, -2.975)]
        panel('Front windscreen', [front(x, y, .020) for x, y in inset],
              .008, mats['glass'], root, (0, -.8, .6))
        tube('Wiper arm', [front(side * .47, -2.971, .039),
                           front(side * .67, -3.163, .041)], .009, mats['dark'], root)
        tube('Wiper blade', [front(side * .43, -3.173, .045),
                             front(side * .95, -3.173, .045)], .012, mats['rubber'], root)

    for side in (-1, 1):
        def point(y, z, offset=.012):
            return (side * (1.40 - max(0, z - 1.61) * (.16 / .89) + offset), y, z)

        outline = [(-2.83, 2.41), (-1.70, 2.41), (-1.67, 1.54),
                   (-1.86, 1.43), (-2.60, 1.43), (-2.82, 1.69)]
        panel('Cab door gasket', [point(y, z) for y, z in outline],
              .018, mats['seam'], root, (side, 0, .18))
        inner = [(-2.79, 2.375), (-1.74, 2.375), (-1.71, 1.56),
                 (-1.88, 1.475), (-2.57, 1.475), (-2.78, 1.71)]
        panel('Cab door', [point(y, z, .026) for y, z in inner],
              .018, mats['panel'], root, (side, 0, .18))
        glazing = [(-2.72, 2.32), (-1.81, 2.32), (-1.82, 2.02), (-2.71, 1.97)]
        panel('Side window frame', [point(y, z, .038) for y, z in glazing],
              .015, mats['dark'], root, (side, 0, .18))
        pane = [(-2.675, 2.285), (-1.86, 2.285), (-1.87, 2.065), (-2.67, 2.02)]
        panel('Side glass', [point(y, z, .05) for y, z in pane],
              .009, mats['glass'], root, (side, 0, .18))
        handle('Door handle', point(-1.81, 1.86, .048), point(-1.81, 1.70, .048),
               (side * .055, 0, 0), mats, root)
        for z in (1.68, 2.28):
            box('Cab door hinge', point(-2.78, z, .05), (.07, .12, .10),
                mats['paint'], .012, root)
        tube('Mirror support', [(side * 1.30, -2.90, 2.34), (side * 1.66, -3.01, 2.36),
                                (side * 1.72, -3.01, 2.08), (side * 1.37, -2.86, 2.02)],
             .021, mats['panel'], root)
        box('Upper mirror mounting pad', (side * 1.285, -2.90, 2.34),
            (.07, .09, .07), mats['panel'], .008, root)
        box('Lower mirror mounting pad', (side * 1.32, -2.86, 2.02),
            (.14, .09, .07), mats['panel'], .008, root)
        box('Mirror housing', (side * 1.72, -3.025, 2.22), (.15, .085, .30),
            mats['dark'], .033, root)
        box('Mirror reflective inset', (side * 1.72, -2.978, 2.22), (.113, .009, .25),
            mats['glass'], .025, root)
        tube('Cab step bracket', [(side * 1.39, -1.74, 1.47), (side * 1.50, -1.48, 1.05),
                                  (side * 1.50, -1.23, 1.05)], .023, mats['panel'], root)
        box('Cab step', (side * 1.46, -1.37, 1.03), (.22, .33, .035), mats['dark'], .007, root)


def _roof_and_sides(mats, root):
    # Closed roof ring and hatches substitute for the varying photographed mounts.
    cylinder('Closed roof ring base', (0, -.76, 2.49), (0, -.76, 2.60), .57,
             mats['panel'], vertices=48, parent=root)
    cylinder('Closed circular hatch', (0, -.76, 2.60), (0, -.76, 2.65), .49,
             mats['paint'], vertices=48, parent=root)
    tube('Hatch division', [(-.46, -.76, 2.657), (.46, -.76, 2.657)],
         .008, mats['seam'], root)
    for x in (-.21, .21):
        handle('Hatch lift handle', (x, -.93, 2.66), (x, -.65, 2.66), (0, 0, .045), mats, root)
    for x in (-.64, .64):
        box('Rear roof hatch seal', (x, 1.65, 2.505), (.93, 1.52, .028), mats['seam'], .045, root)
        box('Rear roof hatch', (x, 1.65, 2.53), (.88, 1.47, .035), mats['panel'], .04, root)
        handle('Rear hatch handle', (x - .12, 1.18, 2.55), (x + .12, 1.18, 2.55),
               (0, 0, .047), mats, root)
        for y in (1.07, 2.23):
            box('Roof hinge', (x + .42, y, 2.555), (.10, .18, .07), mats['paint'], .012, root)
    box('Roof ventilation grille', (.69, -.02, 2.51), (.70, .68, .035), mats['dark'], .02, root)
    for i in range(10):
        box('Vent louvre', (.69, -.29 + i * .06, 2.54), (.66, .028, .028), mats['panel'], .005, root)

    for side in (-1, 1):
        for y, length in [(-.64, .78), (.59, 1.22), (2.05, 1.15)]:
            box('Side storage seam', (side * 1.407, y, 1.88), (.024, length, .59), mats['seam'], .02, root)
            box('Side storage cover', (side * 1.431, y, 1.88), (.035, length - .045, .54),
                mats['panel'], .018, root)
            for end in (-1, 1):
                box('Storage latch', (side * 1.457, y + end * (length / 2 - .11), 2.08),
                    (.035, .06, .11), mats['paint'], .008, root)
            handle('Storage handle', (side * 1.457, y - .09, 1.72),
                   (side * 1.457, y + .09, 1.72), (side * .035, 0, 0), mats, root)
        for y in (-1.2, .22, 2.78):
            handle('Upper grab rail', (side * 1.235, y - .18, 2.46),
                   (side * 1.235, y + .18, 2.46), (side * .04, 0, .07), mats, root)
        for y in (-1.18, 1.14):
            box('Inter-wheel skirt', (side * 1.29, y, 1.10), (.22, .40, .48),
                mats['panel'], .035, root)
        for y in (-2.95, 2.92):
            box('Side marker', (side * 1.42, y, 1.45), (.025, .09, .055), mats['warning'], .009, root)


def _ends(mats, root):
    # The centre rear door sits between projecting corner stowage housings.
    box('Rear door seal', (0, 3.657, 1.54), (1.55, .027, 1.56), mats['seam'], .05, root)
    box('Closed rear door', (0, 3.685, 1.54), (1.49, .035, 1.50), mats['panel'], .045, root)
    handle('Rear door handle', (.53, 3.71, 1.66), (.53, 3.71, 1.43),
           (0, .05, 0), mats, root)
    for z in (1.02, 2.10):
        box('Rear door hinge', (-.74, 3.72, z), (.14, .065, .11), mats['paint'], .01, root)
    for side in (-1, 1):
        box('Rear corner stowage', (side * 1.035, 3.56, 1.94), (.48, .37, .74),
            mats['paint'], .035, root)
        box('Rear stowage cover', (side * 1.035, 3.755, 1.97), (.42, .025, .66),
            mats['panel'], .025, root)
        lamp('Rear lamp', (side * 1.16, 3.72, 1.58), mats, root, rear=True)
        box('Front lamp mounting bracket', (side * 1.18, -3.56, 1.17),
            (.30, .17, .08), mats['panel'], .012, root)
        lamp('Front lamp', (side * 1.34, -3.60, 1.10), mats, root)
        for z in (1.42, 1.24):
            box('Tow eye mounting pad', (side * .91, -3.706, z),
                (.08, .034, .055), mats['panel'], .006, root)
        handle('Front tow eye', (side * .91, -3.725, 1.42), (side * .91, -3.725, 1.24),
               (0, -.06, -.025), mats, root)
        tube('Rear step bracket', [(side * .48, 3.42, .81), (side * .48, 3.62, .69)],
             .025, mats['panel'], root)
    box('Rear step', (0, 3.64, .67), (1.40, .24, .07), mats['panel'], .014, root)
    for name, x0, x1, y0, y1, offset, mat in [
        ('Front inspection seal', -.89, -.31, -3.58, -3.34, .009, mats['seam']),
        ('Front inspection cover', -.86, -.34, -3.56, -3.36, .019, mats['paint'])
    ]:
        outline = [(x, y, 1.76 + (y + 3.70) * (.24 / .42) + offset)
                   for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
        panel(name, outline, .012, mat, root, (0, -.5, .86))


def build_patria(mats, root):
    """Build a three-axle exterior; return six pivots rotating on local X."""
    _hull(mats, root)
    _cab(mats, root)
    _roof_and_sides(mats, root)
    _ends(mats, root)
    pivots = {}
    for axle, y in [('f', -2.28), ('m', .02), ('r', 2.22)]:
        for side, label in [(-1, 'l'), (1, 'r')]:
            name = 'wheel_' + axle + label
            pivots[name] = wheel(name, (side * 1.25, y, .645), side, mats, root)
            wheel_arch(side, y, mats, root)
            box('Rear mud flap', (side * 1.25, y + .69, .57), (.39, .025, .45),
                mats['rubber'], .008, root)
    return pivots

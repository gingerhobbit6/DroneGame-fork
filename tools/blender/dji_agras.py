"""Stock DJI Agras T30 exterior study, a six-rotor agricultural aircraft.

Original decorative game geometry based on DJI photographs and the exterior
overview drawing. No internal plumbing, release mechanism or weapon attachment.
Metres, Z up, nose -Y; the visible propellers rotate around local Z pivots.
"""

import math

from apache_primitives import box, cylinder, sphere, tube
from dji_enterprise import motor, optic, shell, visual_rotor


def _body(mats, root):
    box('T30 black chassis perimeter', (0, 0, 1.235), (0.62, 0.68, 0.075),
        mats['dark'], bevel=0.035, parent=root)
    shell('T30 pale moulded upper housing', [(-0.355, 0.238, 1.225, 1.307),
          (-0.275, 0.294, 1.22, 1.366), (0.225, 0.286, 1.227, 1.374),
          (0.345, 0.226, 1.235, 1.325)], mats['paint'], root, 0.025)
    shell('T30 moulded agricultural tank', [(-0.235, 0.139, 0.977, 1.25),
          (-0.15, 0.19, 0.95, 1.267), (0.163, 0.19, 0.95, 1.267),
          (0.25, 0.14, 0.98, 1.25)], mats['paint'], root, 0.025)
    # Surface ribs and a restrained centre seam suggest the moulded stock tank.
    for side in (-1, 1):
        tube('T30 tank moulding rib', [(side * 0.174, -0.15, 1.01),
             (side * 0.192, -0.07, 1.12), (side * 0.192, 0.13, 1.228)],
             0.008, mats['paint'], parent=root)
        box('T30 front heat-sink body', (side * 0.158, -0.306, 1.257),
            (0.13, 0.105, 0.055), mats['metal'], bevel=0.008, parent=root)
        for i in range(9):
            box('T30 external cooling fin', (side * 0.158 - 0.052 + i * 0.013, -0.308, 1.292),
                (0.003, 0.09, 0.022), mats['panel'], bevel=0.0007, parent=root)
        cylinder('T30 small positioning antenna', (side * 0.208, -0.19, 1.352),
                 (side * 0.208, -0.19, 1.391), 0.024, mats['dark'],
                 vertices=24, radius2=0.019, parent=root)
    box('T30 removable commercial battery casing', (0, 0.249, 1.302),
        (0.237, 0.24, 0.226), mats['dark'], bevel=0.016, parent=root)
    for side in (-1, 1):
        box('T30 battery carrying handle riser', (side * 0.07, 0.25, 1.422),
            (0.018, 0.029, 0.034), mats['dark'], bevel=0.005, parent=root)
    box('T30 battery carrying handle', (0, 0.25, 1.437), (0.158, 0.031, 0.017),
        mats['dark'], bevel=0.006, parent=root)
    cylinder('T30 round stock tank cap', (0.132, 0.075, 1.369), (0.132, 0.075, 1.405),
             0.052, mats['dark'], vertices=40, parent=root)
    cylinder('T30 top sensor cover', (-0.07, -0.056, 1.37), (-0.07, -0.056, 1.392),
             0.047, mats['panel'], vertices=32, parent=root)
    for fore in (-1, 1):
        y = fore * 0.359
        box('T30 integrated FPV camera housing', (0, y, 1.193), (0.117, 0.047, 0.063),
            mats['dark'], bevel=0.007, parent=root)
        optic('T30 stock FPV optic', (0, y + fore * 0.025, 1.193), 0.019,
              mats, root, (0, fore, 0))
        for side in (-1, 1):
            box('T30 paired exterior light pane', (side * 0.041, y + fore * 0.027, 1.193),
                (0.017, 0.003, 0.042), mats['stencil'], bevel=0.006, parent=root)
    sphere('T30 underside stock sensor fairing', (0, -0.02, 0.935),
           (0.073, 0.068, 0.028), mats['panel'], parent=root, segments=32, rings=12)


def _landing_gear(mats, root):
    for side in (-1, 1):
        for fore in (-1, 1):
            a = (side * 0.236, fore * 0.205, 1.235)
            b = (side * 0.334, fore * 0.305, 0.70)
            cylinder('T30 long landing strut', a, b, 0.022, mats['carbon'],
                     vertices=24, parent=root)
            cylinder('T30 strut upper clamp', a, (a[0] + side * 0.014, a[1], a[2] - 0.07),
                     0.029, mats['dark'], vertices=24, parent=root)
        tube('T30 curved landing skid', [(side * 0.334, -0.409, 0.736),
             (side * 0.334, -0.411, 0.704), (side * 0.334, -0.38, 0.686),
             (side * 0.334, 0.383, 0.686), (side * 0.334, 0.415, 0.71)],
             0.022, mats['carbon'], parent=root)
        for y in (-0.365, 0.365):
            cylinder('T30 skid rubber sleeve', (side * 0.334, y - 0.04, 0.687),
                     (side * 0.334, y + 0.04, 0.687), 0.024, mats['rubber'],
                     vertices=24, parent=root)
    for fore in (-1, 1):
        cylinder('T30 landing frame cross brace', (-0.297, fore * 0.268, 0.9),
                 (0.297, fore * 0.268, 0.9), 0.01, mats['dark'], vertices=16, parent=root)


def _stock_spray_bar(index, angle, end, mats, root):
    """Only the visible stock agricultural bar silhouette, without fluid internals."""
    c, s = math.cos(angle), math.sin(angle)
    px, py, _ = end
    px, py = px - c * 0.075, py - s * 0.075
    cylinder('T30 stock bar hanger', (px, py, 1.344), (px, py, 1.057),
             0.014, mats['dark'], vertices=20, parent=root)
    tube('T30 visible exterior hose', [(c * 0.32, s * 0.32, 1.295),
         (px, py, 1.335), (px + c * 0.026, py + s * 0.026, 1.11), (px, py, 1.07)],
         0.0045, mats['rubber'], parent=root)
    # Front and rear stock assemblies have four ends; the four lateral bars have two.
    offsets = (-0.045, 0.045) if index in (1, 4) else (0,)
    for offset in offsets:
        mid = (px + c * offset, py + s * offset, 1.055)
        ends = [(mid[0] - s * side * 0.15, mid[1] + c * side * 0.15, mid[2])
                for side in (-1, 1)]
        cylinder('T30 stock exterior spray bar', ends[0], ends[1], 0.009,
                 mats['dark'], vertices=16, parent=root)
        for x, y, z in ends:
            cylinder('T30 orange nozzle housing', (x, y, z - 0.019), (x, y, z),
                     0.014, mats['warning'], vertices=12, parent=root)


def build_agrast30(mats, root):
    """Stock six-rotor T30, centred near Z=1.1; unfolded decorative exterior."""
    _body(mats, root)
    _landing_gear(mats, root)
    rotors = {}
    for i in range(6):
        angle = -math.pi / 2 + i * math.pi / 3
        c, s = math.cos(angle), math.sin(angle)
        start, end = (c * 0.273, s * 0.273, 1.305), (c * 1.0725, s * 1.0725, 1.376)
        cylinder('T30 long carbon frame arm', start, end, 0.021,
                 mats['carbon'], vertices=24, parent=root)
        cylinder('T30 folding hinge sleeve', start, (c * 0.395, s * 0.395, 1.316),
                 0.034, mats['dark'], vertices=24, parent=root)
        for radius in (0.5, 0.82):
            z = 1.305 + (radius - 0.273) * 0.071 / 0.7995
            cylinder('T30 narrow arm clamp', (c * radius, s * radius, z),
                     (c * (radius + 0.018), s * (radius + 0.018), z + 0.0016),
                     0.024, mats['dark'], vertices=20, parent=root)
        motor('T30 outboard motor', (end[0], end[1], 1.413), 0.057, 0.072, mats, root)
        box('T30 outboard exterior housing', (end[0], end[1], 1.365),
            (0.119, 0.099, 0.028), mats['dark'], bevel=0.012, parent=root)
        _stock_spray_bar(i + 1, angle, end, mats, root)
        name = f'rotor_{i + 1}'
        # A display pose, not a physical stop: rotating blades use a larger envelope.
        phase = 0.6 if i in (0, 3) else (-0.16 if i % 2 else 0.16)
        rotors[name] = visual_rotor(name, (end[0], end[1], 1.46), 0.4826,
                                    mats, root, phase, mats['warning'])
    return rotors

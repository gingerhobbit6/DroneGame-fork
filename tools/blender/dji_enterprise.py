"""Photograph-led stock DJI M30T and M300 RTK exterior game meshes.

Original approximate geometry, no functional internals. Sources and scale notes
are recorded in output/drones/dji-enterprise-research.md. Metres, nose -Y, Z up.
The M300 is shown with DJI's optional commercial Zenmuse H20T camera.
"""

import math

import bpy

from apache_primitives import box, cylinder, mesh, sphere, tube


def shell(name, sections, material, root, bevel=0.003):
    """Loft chamfered rectangular body sections (y, half-width, bottom, top)."""
    vertices = []
    for y, width, bottom, top in sections:
        height = top - bottom
        vertices += [(width * x, y, bottom + height * z)
                     for x, z in [(0.72, 1), (-0.72, 1), (-1, 0.77), (-1, 0.23),
                                  (-0.72, 0), (0.72, 0), (1, 0.23), (1, 0.77)]]
    faces = [tuple(reversed(range(8)))]
    for row in range(len(sections) - 1):
        faces += [(row * 8 + i, row * 8 + (i + 1) % 8,
                   (row + 1) * 8 + (i + 1) % 8, (row + 1) * 8 + i) for i in range(8)]
    faces.append(tuple((len(sections) - 1) * 8 + i for i in range(8)))
    return mesh(name, vertices, faces, material, bevel=bevel, parent=root)


def optic(name, loc, radius, mats, root, direction=(0, -1, 0)):
    def point(offset):
        return tuple(loc[i] + direction[i] * offset for i in range(3))
    cylinder(name + ' bezel', point(-0.002), point(0.002), radius, mats['dark'],
             vertices=24, parent=root)
    cylinder(name + ' glass', point(0.0025), point(0.0034), radius * 0.78,
             mats['lens'], vertices=24, parent=root)
    cylinder(name + ' dark aperture centre', point(0.0035), point(0.0039), radius * 0.49,
             mats['dark'], vertices=24, parent=root)


def visual_rotor(name, centre, radius, mats, root, phase=0, tip_material=None):
    """Two visual folding blades around a named local-Z animation pivot."""
    prop = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(prop)
    prop.parent = root
    prop.location = centre
    prop.rotation_euler.z = phase
    cylinder(name + ' blade clamp', (0, 0, -radius * 0.018), (0, 0, radius * 0.018),
             radius * 0.075, mats['dark'], vertices=24, parent=prop)
    cylinder(name + ' hub fastener', (0, 0, radius * 0.019), (0, 0, radius * 0.025),
             radius * 0.027, mats['metal'], vertices=12, parent=prop)
    outline = [(0.055, -0.019), (0.2, -0.072), (0.48, -0.09),
               (0.83, -0.061), (1, -0.017), (0.985, 0.008),
               (0.72, 0.029), (0.34, 0.043), (0.08, 0.026)]
    for side in (-1, 1):
        vertices = []
        for face in (-1, 1):
            vertices += [(side * r * radius, side * w * radius,
                          (w * 0.15 + face * 0.004) * radius) for r, w in outline]
        n = len(outline)
        faces = [tuple(reversed(range(n))), tuple(range(n, n * 2))]
        faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        mesh(name + ' tapered blade', vertices, faces, mats['carbon'],
             bevel=radius * 0.002, parent=prop)
        if tip_material is not None:
            tip = [(0.935, -0.034), (1, -0.017), (0.985, 0.008), (0.928, 0.012)]
            verts = [(side * r * radius, side * w * radius, (w * 0.15 + 0.006) * radius)
                     for r, w in tip]
            mesh(name + ' visible tip marking', verts, [(0, 1, 2, 3)], tip_material, parent=prop)
    return prop


def motor(name, centre, radius, height, mats, root):
    x, y, z = centre
    cylinder(name + ' housing', (x, y, z - height / 2), (x, y, z + height / 2),
             radius, mats['dark'], vertices=32, parent=root)
    for offset in (-0.31, 0.29):
        cylinder(name + ' narrow casing ring', (x, y, z + offset * height),
                 (x, y, z + (offset + 0.045) * height), radius * 1.016,
                 mats['panel'], vertices=32, parent=root)
    for i in range(10):
        a = i * math.tau / 10
        px, py = x + radius * 0.83 * math.cos(a), y + radius * 0.83 * math.sin(a)
        box(name + ' small top vent', (px, py, z + height / 2 + 0.0005),
            (radius * 0.15, radius * 0.15, 0.001), mats['rubber'], bevel=0.0003, parent=root)


def _camera_m30(mats, root):
    cylinder('M30 integrated gimbal yaw cover', (0, -0.115, 0.697), (0, -0.115, 0.727),
             0.022, mats['panel'], vertices=28, parent=root)
    for side in (-1, 1):
        box('M30 compact gimbal side bracket', (side * 0.045, -0.122, 0.651),
            (0.008, 0.038, 0.07), mats['dark'], bevel=0.003, parent=root)
        cylinder('M30 gimbal side pivot', (side * 0.041, -0.122, 0.65),
                 (side * 0.05, -0.122, 0.65), 0.012, mats['panel'], parent=root)
    box('M30T four-sensor camera body', (0, -0.124, 0.647), (0.081, 0.057, 0.065),
        mats['paint'], bevel=0.006, parent=root)
    box('M30T front face', (0, -0.155, 0.647), (0.076, 0.005, 0.059),
        mats['panel'], bevel=0.003, parent=root)
    box('M30T rectangular front window', (-0.012, -0.159, 0.662), (0.039, 0.002, 0.02),
        mats['glass'], bevel=0.002, parent=root)
    for x, z, radius in [(0.025, 0.663, 0.0065), (-0.016, 0.631, 0.015), (0.024, 0.631, 0.009)]:
        optic('M30T camera aperture', (x, -0.16, z), radius, mats, root)
    for i in range(9):
        box('M30T external cooling fin', (-0.03 + i * 0.0075, -0.122, 0.683),
            (0.002, 0.043, 0.009), mats['metal'], bevel=0.0005, parent=root)


def _m30_body(mats, root):
    shell('M30 compact upper shell', [(-0.144, 0.052, 0.741, 0.787),
          (-0.103, 0.063, 0.724, 0.8), (0.105, 0.061, 0.71, 0.789),
          (0.145, 0.052, 0.72, 0.773)], mats['paint'], root, 0.004)
    box('M30 lower structural body', (0, 0.012, 0.698), (0.109, 0.225, 0.06),
        mats['dark'], bevel=0.008, parent=root)
    for side in (-1, 1):
        box('M30 paired battery casing', (side * 0.03, 0.065, 0.734),
            (0.055, 0.143, 0.073), mats['panel'], bevel=0.006, parent=root)
        box('M30 battery latch', (side * 0.031, 0.132, 0.775),
            (0.024, 0.016, 0.006), mats['rubber'], bevel=0.0015, parent=root)
        for y in (-0.063, 0.066):
            optic('M30 lateral vision', (side * 0.063, y, 0.768), 0.0065,
                  mats, root, (side, 0, 0))
        for y in (-0.06, 0.098):
            top = .8 - (y + .103) * .011 / .208 + .001
            optic('M30 upward vision', (side * 0.034, y, top), 0.006,
                  mats, root, (0, 0, 1))
    for x, z, radius in [(-0.042, 0.765, 0.009), (0.042, 0.765, 0.009),
                          (-0.01, 0.767, 0.012), (0.014, 0.774, 0.0048), (0.014, 0.758, 0.0048)]:
        optic('M30 nose vision aperture', (x, -0.147, z), radius, mats, root)
    cylinder('M30 top beacon', (0, -0.018, 0.797), (0, -0.018, 0.802),
             0.006, mats['stencil'], vertices=16, parent=root)
    for i in range(7):
        box('M30 side ventilation recess', (0.0627, -0.03 + i * 0.012, 0.746),
            (0.0015, 0.007, 0.009), mats['dark'], bevel=0.0003, parent=root)
    _camera_m30(mats, root)


def build_matrice30t(mats, root):
    """Stock M30T: compact quad, integral four-aperture camera, 668 mm diagonal."""
    _m30_body(mats, root)
    rotors = {}
    for side, side_name in ((-1, 'l'), (1, 'r')):
        for fore, fore_name in ((-1, 'f'), (1, 'r')):
            x, y = side * 0.261, fore * 0.208
            z = 0.707 if fore < 0 else 0.766
            attach = (side * 0.054, fore * 0.081, z)
            cylinder('M30 carbon arm', attach, (x, y, z), 0.009, mats['carbon'], vertices=24, parent=root)
            box('M30 arm folding collar', attach, (0.037, 0.033, 0.028),
                mats['dark'], bevel=0.004, parent=root)
            cylinder('M30 folding hinge', (attach[0], attach[1], z - 0.02),
                     (attach[0], attach[1], z + 0.02), 0.006, mats['panel'], parent=root)
            motor('M30 motor', (x, y, 0.72 if fore < 0 else 0.752), 0.024, 0.034, mats, root)
            if fore < 0:
                cylinder('M30 front downward antenna', (x, y, 0.696), (x, y - 0.004, 0.603),
                         0.019, mats['dark'], vertices=20, radius2=0.012, parent=root)
            else:
                cylinder('M30 rear GNSS mounting neck', (x, y, 0.766), (x, y, 0.780),
                         0.013, mats['dark'], vertices=20, parent=root)
                cylinder('M30 rear GNSS cap', (x, y, 0.778), (x, y, 0.816),
                         0.021, mats['dark'], vertices=24, radius2=0.017, parent=root)
            name = 'rotor_' + fore_name + side_name
            rotors[name] = visual_rotor(name, (x, y, 0.74), 0.2032, mats, root,
                                        side * fore * 0.5, mats['warning'])
    return rotors


def _camera_h20t(mats, root):
    cylinder('H20T standard gimbal connector', (0, -0.04, 0.667), (0, -0.04, 0.691),
             0.023, mats['dark'], vertices=32, parent=root)
    tube('H20T sloping gimbal support', [(0, -0.04, 0.667), (0.048, -0.005, 0.62),
                                       (0.048, -0.005, 0.586)], 0.011, mats['panel'], parent=root)
    box('H20T camera block', (0, -0.068, 0.565), (0.125, 0.105, 0.097),
        mats['panel'], bevel=0.009, parent=root)
    cylinder('H20T visible side hinge', (0.057, -0.056, 0.566), (0.074, -0.056, 0.566),
             0.024, mats['dark'], vertices=28, parent=root)
    for x, z, radius in [(-0.028, 0.554, 0.027), (0.034, 0.549, 0.019), (0.008, 0.594, 0.006)]:
        optic('H20T front optic', (x, -0.124, z), radius, mats, root)
    box('H20T rectangular front window', (0.035, -0.126, 0.589), (0.036, 0.003, 0.027),
        mats['glass'], bevel=0.003, parent=root)
    for i in range(9):
        box('H20T shallow cooling rib', (-0.041 + i * 0.01, -0.032, 0.617),
            (0.002, 0.035, 0.007), mats['dark'], bevel=0.0005, parent=root)


def _m300_body(mats, root):
    shell('M300 tall central housing', [(-0.143, 0.064, 0.701, 0.846),
          (-0.105, 0.079, 0.688, 0.882), (0.117, 0.078, 0.702, 0.866),
          (0.153, 0.067, 0.719, 0.842)], mats['paint'], root, 0.006)
    for side in (-1, 1):
        box('M300 twin battery casing', (side * 0.041, 0.103, 0.786),
            (0.071, 0.109, 0.117), mats['panel'], bevel=0.006, parent=root)
        box('M300 rear battery release', (side * 0.034, 0.162, 0.796),
            (0.039, 0.009, 0.018), mats['dark'], bevel=0.002, parent=root)
        optic('M300 side vision', (side * 0.08, 0.01, 0.853), 0.009,
              mats, root, (side, 0, 0))
        optic('M300 upward vision', (side * 0.045, -0.063, 0.883), 0.008,
              mats, root, (0, 0, 1))
    for x, z, radius in [(-0.045, 0.824, 0.01), (0.045, 0.824, 0.01),
                          (-0.008, 0.825, 0.016), (0.02, 0.833, 0.004), (0.02, 0.818, 0.004)]:
        optic('M300 front vision', (x, -0.146, z), radius, mats, root)
    for i in range(12):
        vent = box('M300 top heat-sink recess', (-0.055 + i * 0.01, 0.012, 0.8746),
                   (0.0035, 0.077, 0.002), mats['dark'], bevel=0.0005, parent=root)
        vent.rotation_euler.x = math.atan(-.016 / .222)
    for side in (-1, 1):
        for fore in (-1, 1):
            cylinder('M300 sloping landing strut', (side * 0.079, fore * 0.09, 0.715),
                     (side * 0.192, fore * 0.159, 0.484), 0.012, mats['carbon'], vertices=24, parent=root)
        cylinder('M300 landing skid', (side * 0.195, -0.259, 0.476),
                 (side * 0.195, 0.24, 0.476), 0.012, mats['carbon'], vertices=24, parent=root)
        for y in (-0.252, 0.233):
            cylinder('M300 skid rubber end', (side * 0.195, y - 0.009, 0.476),
                     (side * 0.195, y + 0.009, 0.476), 0.014, mats['rubber'], parent=root)
    _camera_h20t(mats, root)


def build_matrice300(mats, root):
    """M300 RTK with the photographed commercial H20T, not an M350 airframe."""
    _m300_body(mats, root)
    rotors = {}
    for side, side_name in ((-1, 'l'), (1, 'r')):
        for fore, fore_name in ((-1, 'f'), (1, 'r')):
            x, y, z = side * 0.295, fore * 0.337, 0.756
            attach = (side * 0.075, fore * 0.094, z)
            cylinder('M300 carbon arm', attach, (x, y, z), 0.0145, mats['carbon'], vertices=24, parent=root)
            cylinder('M300 arm locking collar', attach,
                     (attach[0] + side * 0.035, attach[1] + fore * 0.037, z),
                     0.022, mats['dark'], vertices=20, parent=root)
            motor('M300 underslung motor', (x, y, 0.728), 0.034, 0.038, mats, root)
            if fore > 0:
                cylinder('M300 RTK antenna stem', (x, y, 0.76), (x, y, 0.797),
                         0.008, mats['dark'], parent=root)
                cylinder('M300 RTK antenna cap', (x, y, 0.789), (x, y, 0.831),
                         0.026, mats['dark'], radius2=0.02, vertices=24, parent=root)
            else:
                shell('M300 upright front antenna', [(y - 0.011, 0.006, 0.754, 0.839),
                      (y + 0.011, 0.009, 0.754, 0.839)], mats['dark'], root, 0.002).location.x = x
            name = 'rotor_' + fore_name + side_name
            rotors[name] = visual_rotor(name, (x, y, 0.704), 0.2667, mats, root,
                                        side * fore * 0.6, mats['stencil'])
    return rotors

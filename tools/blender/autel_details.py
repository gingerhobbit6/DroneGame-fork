"""Small original visual parts for the two photographed Autel quadcopters."""

import math

import bpy
from mathutils import Vector

from apache_primitives import box, cylinder, mesh


def shell(name, sections, material, root):
    """Rounded rectangular display skin, not a measured mechanical surface."""
    count = 32
    vertices = []
    for y, width, low, high in sections:
        for i in range(count):
            angle = i * math.tau / count
            x, z = math.cos(angle), math.sin(angle)
            x = math.copysign(abs(x) ** .48, x)
            z = math.copysign(abs(z) ** .48, z)
            vertices.append((width * x, y, (low + high) / 2 + (high - low) / 2 * z))
    faces = [tuple(reversed(range(count)))]
    for row in range(len(sections) - 1):
        for i in range(count):
            j = (i + 1) % count
            faces.append((row * count + i, row * count + j,
                          (row + 1) * count + j, (row + 1) * count + i))
    faces.append(tuple((len(sections) - 1) * count + i for i in range(count)))
    obj = mesh(name, vertices, faces, material, smooth=True, parent=root)
    modifier = obj.modifiers.new("Soft moulded shell", "SUBSURF")
    modifier.levels = 1
    return obj


def beam(name, start, end, width, height, material, root, taper=.8):
    start, end = Vector(start), Vector(end)
    direction = (end - start).normalized()
    across = Vector((-direction.y, direction.x, 0)).normalized()
    vertices = []
    for centre, scale in [(start, 1), (end, taper)]:
        for x, z in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
            vertices.append(tuple(centre + across * (x * width * scale / 2)
                                  + Vector((0, 0, z * height * scale / 2))))
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return mesh(name, vertices, faces, material, bevel=.0025, smooth=False, parent=root)


def glass_disc(name, location, radius, axis, materials, root, accent=None):
    centre, normal = Vector(location), Vector(axis).normalized()
    cylinder(name + " outer rim", centre, centre + normal * .0016,
             radius, accent or materials["metal"], vertices=32, parent=root)
    cylinder(name + " dark bezel", centre + normal * .0016, centre + normal * .0022,
             radius * .87, materials["dark"], vertices=32, parent=root)
    cylinder(name + " optical surface", centre + normal * .0022, centre + normal * .0026,
             radius * .66, materials["lens"], vertices=32, parent=root)
    cylinder(name + " lens centre", centre + normal * .0026, centre + normal * .0028,
             radius * .36, materials["glass"], vertices=24, parent=root)


def rotor(name, position, radius, materials, root, phase):
    pivot = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent = root
    pivot.location = position
    pivot.rotation_euler.z = phase
    pivot["axis"] = "y"  # Blender Z becomes vertical glTF Y.
    for sign in (-1, 1):
        points = [(sign * radius * x, sign * radius * y)
                  for x, y in [(.05, -.035), (.23, -.092), (.54, -.10),
                               (.87, -.064), (1, -.018), (.97, .014),
                               (.73, .038), (.36, .064), (.08, .035)]]
        vertices = [(x, y, z) for z in (-.0007, .0007) for x, y in points]
        count = len(points)
        faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
        faces += [(i, (i + 1) % count, (i + 1) % count + count, i + count)
                  for i in range(count)]
        mesh("Foldable propeller blade", vertices, faces, materials["dark"],
             bevel=.0006, smooth=True, parent=pivot)
        cylinder("Blade hinge cap", (sign * .006, 0, .0005), (sign * .006, 0, .0018),
                 .0024, materials["metal"], vertices=12, parent=pivot)
    cylinder("Propeller hub", (0, 0, -.004), (0, 0, .002), .008,
             materials["dark"], vertices=24, parent=pivot)
    cylinder("Propeller centre fastener", (0, 0, .002), (0, 0, .003), .0021,
             materials["metal"], vertices=12, parent=pivot)
    return pivot


def arms(materials, root, *, maximum):
    moving = {}
    lateral, longitudinal = (.185, .141) if maximum else (.163, .113)
    radius = .1397 if maximum else .116
    for front, end in [(True, -1), (False, 1)]:
        for side, suffix in [(-1, "l"), (1, "r")]:
            x, y = side * lateral, end * longitudinal
            z = (.738 if front else .709) if maximum else (.718 if front else .702)
            start = (side * .045, -.065 if front else .078,
                     (.745 if front else .704) if maximum else (.708 if front else .684))
            paint = materials["paint"] if maximum else materials["dark"]
            beam("Deployed folding arm", start, (x, y, z), .025 if maximum else .023,
                 .020 if maximum else .017, paint, root)
            cylinder("Visible folding-arm hinge", (start[0], start[1], start[2] - .012),
                     (start[0], start[1], start[2] + .012), .014 if maximum else .012,
                     materials["panel"] if maximum else materials["dark"], parent=root)
            cylinder("Motor lower shell", (x, y, z - .010), (x, y, z + .008),
                     .0145 if maximum else .013, paint, vertices=28, parent=root)
            cylinder("Motor dark top", (x, y, z + .008), (x, y, z + .021),
                     .0135 if maximum else .012, materials["dark"], vertices=28, parent=root)
            cylinder("Motor accent ring", (x, y, z + .018), (x, y, z + .019),
                     .0136 if maximum else .0121,
                     materials["metal"] if maximum else materials["marking_red"], parent=root)
            cylinder("Motor cap", (x, y, z + .021), (x, y, z + .023),
                     .0105, materials["metal"], vertices=24, parent=root)
            bottom = .630 if maximum else .640
            angle = side * math.radians(9 if front else 6)
            length = z - .006 - bottom
            foot = box("Landing foot", (x - side * .008, y, (z - .006 + bottom) / 2),
                       (.012, .016, length), paint, bevel=.002, parent=root)
            foot.rotation_euler.y = angle
            pad = box("Landing foot rubber", (x - side * .008 - math.sin(angle) * length / 2,
                      y, bottom + (1 - math.cos(angle)) * length / 2), (.012, .016, .003),
                      materials["rubber"], bevel=.001, parent=root)
            pad.rotation_euler.y = angle
            box("Arm status-light cover", (x, y - .013, z - .003), (.010, .003, .005),
                materials["glass"], bevel=.001, parent=root)
            name = f"rotor_{'f' if front else 'r'}{suffix}"
            phase = math.radians((20 if front else 95) * side)
            moving[name] = rotor(name, (x, y, z + .025), radius, materials, root, phase)
    return moving


def gimbal_mount(materials, root, y, z, width, camera_z):
    cylinder("Gimbal upper swivel", (0, y, z - .005), (0, y, z + .008),
             .014, materials["metal"], vertices=28, parent=root)
    shoulder_z = camera_z + min(.033, (z - camera_z) * .70)
    box("Solid gimbal neck", (0, y + .006, (z + shoulder_z) / 2),
        (.022, .020, z - shoulder_z + .006), materials["dark"], bevel=.003, parent=root)
    box("Camera cradle shoulder", (0, y + .004, shoulder_z),
        (width + .004, .022, .007), materials["dark"], bevel=.002, parent=root)
    for side in (-1, 1):
        box("Camera cradle side", (side * width / 2, y - .003, (shoulder_z + camera_z) / 2),
            (.006, .023, shoulder_z - camera_z + .004), materials["dark"],
            bevel=.0018, parent=root)
        cylinder("Gimbal side cap", (side * width / 2, y - .010, camera_z),
                 (side * (width / 2 + .004), y - .010, camera_z), .009,
                 materials["metal"], vertices=24, parent=root)

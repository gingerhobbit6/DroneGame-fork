"""Original exterior shapes shared by the compact DJI visual game assets."""

import math

import bpy
from mathutils import Vector

from apache_primitives import box, cylinder, mesh, sphere, tube


def compact_materials(materials):
    """Keep tiny optical windows dark under the shared, bright studio lights."""
    mats = dict(materials)
    for key, colour, roughness in [
        ("lens", (.006, .012, .014), .24),
        ("glass", (.003, .006, .008), .24),
    ]:
        material = mats[key].copy()
        material.name += " compact optical glass"
        material.diffuse_color = (*colour, 1)
        shader = material.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = (*colour, 1)
        shader.inputs["Roughness"].default_value = roughness
        shader.inputs["Metallic"].default_value = .06
        mats[key] = material
    return mats


def shell(name, sections, mat, root, exponent=.62):
    """Smooth moulded casing through rounded rectangular cross-sections."""
    vertices = []
    count = 24
    for y, width, z, height in sections:
        for i in range(count):
            a = math.tau * i / count
            x = math.copysign(abs(math.cos(a)) ** exponent, math.cos(a))
            h = math.copysign(abs(math.sin(a)) ** exponent, math.sin(a))
            vertices.append((width * x, y, z + height * h))
    faces = [tuple(reversed(range(count)))]
    for ring in range(len(sections) - 1):
        for i in range(count):
            j = (i + 1) % count
            faces.append((ring * count + i, ring * count + j,
                          (ring + 1) * count + j, (ring + 1) * count + i))
    faces.append(tuple((len(sections) - 1) * count + i for i in range(count)))
    # Outward normals are needed by surface ray casts before export consolidation.
    faces = [tuple(reversed(face)) for face in faces]
    obj = mesh(name, vertices, faces, mat, smooth=True, parent=root)
    modifier = obj.modifiers.new("Moulded shell curvature", "SUBSURF")
    modifier.levels = 1
    modifier.render_levels = 1
    return obj


def surface_seam(body, samples, mat, root):
    """Place a fine parting line directly on the evaluated casing surface."""
    bpy.context.view_layer.update()
    evaluated = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    points = []
    for x, y in samples:
        hit, point, normal, _ = evaluated.ray_cast(Vector((x, y, 1)), Vector((0, 0, -1)))
        if hit:
            points.append(point + normal * .00015)
    if len(points) > 1:
        tube("Battery moulding parting line", points, .00025, mat, root)


def strut(name, start, end, width, depth, mat, root, taper=.8):
    """Closed, softly edged arm or landing leg, without internal mechanisms."""
    a, b = Vector(start), Vector(end)
    obj = box(name, (a + b) / 2, (width, depth, (b - a).length), mat,
              bevel=min(width, depth) * .23, parent=root)
    for v in obj.data.vertices:
        if v.co.z > 0:
            v.co.x *= taper
            v.co.y *= taper
    obj.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return obj


def lens(name, point, radius, mats, root, direction=(0, -1, 0)):
    """Visible closed glass aperture only."""
    a, d = Vector(point), Vector(direction).normalized()
    surfaces = [
        cylinder(name + " bezel", a, a + d * .0018, radius,
                 mats["dark"], vertices=32, parent=root),
        cylinder(name + " glass", a + d * .0019, a + d * .0024,
                 radius * .78, mats["lens"], vertices=32, parent=root),
        cylinder(name + " inner aperture", a + d * .00245, a + d * .0026,
                 radius * .42, mats["glass"], vertices=24, parent=root),
    ]
    for obj in surfaces:
        for face in obj.data.polygons:
            if len(face.vertices) > 4:
                face.use_smooth = False


def surface_lens(name, body, x, y, radius, mats, root):
    """Seat upper windows on the real casing, avoiding gaps and clipping."""
    bpy.context.view_layer.update()
    evaluated = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    hit, point, normal, _ = evaluated.ray_cast(Vector((x, y, 1)), Vector((0, 0, -1)))
    if not hit:
        raise ValueError(f"{name}: casing surface missing at {(x, y)}")
    lens(name, point + normal * .0001, radius, mats, root, normal)


def surface_marker(name, body, x, y, width, length, mat, root):
    """Conform a closed, shallow status mark to four evaluated skin points."""
    bpy.context.view_layer.update()
    evaluated = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    samples = []
    for dx, dy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
        origin = Vector((x + dx * width / 2, y + dy * length / 2, 1))
        hit, point, normal, _ = evaluated.ray_cast(origin, Vector((0, 0, -1)))
        if not hit or normal.z <= 0:
            raise ValueError(f"{name}: outward upper skin missing")
        samples.append((point, normal))
    vertices = [point + normal * offset for offset in (-.0001, .0003)
                for point, normal in samples]
    faces = [(3, 2, 1, 0), (4, 5, 6, 7)]
    faces += [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]
    return mesh(name, vertices, faces, mat, parent=root)


def camera_face(name, point, width, height, mats, root):
    box(name + " face rim", point, (width, .0024, height), mats["metal"],
        bevel=.0035, parent=root)
    x, y, z = point
    box(name + " black face", (x, y - .0015, z),
        (width - .0028, .002, height - .0028), mats["dark"],
        bevel=.003, parent=root)


def pro_camera_housing(y, z, mats, root):
    """The Pro's three-camera casing narrows towards its lower corners."""
    outline = [(-.026, .026), (.026, .026), (.031, .018), (.025, -.024),
               (.018, -.027), (-.018, -.027), (-.025, -.024), (-.031, .018)]
    vertices = [(x, y - .018, z + h) for x, h in outline]
    vertices += [(x * .86, y + .018, z + h * .93) for x, h in outline]
    faces = [tuple(reversed(range(8))), tuple(range(8, 16))]
    faces += [(i, (i + 1) % 8, (i + 1) % 8 + 8, i + 8) for i in range(8)]
    mesh("Pro tapered triple camera casing", vertices, faces, mats["dark"],
         bevel=.003, parent=root)
    face = [(x * .93, y - .020, z + h * .93) for x, h in outline]
    mesh("Pro tapered camera face", face, [tuple(reversed(range(8)))],
         mats["dark"], parent=root)


def gimbal_yoke(width, y, z, mats, root, mini=False):
    """Decorative external suspension outline. No rig or functional assembly."""
    radius = .010 if mini else .012
    for sign in (-1, 1):
        x = sign * width / 2
        cylinder("Camera side pivot cover", (x, y, z),
                 (x + sign * .004, y, z), radius, mats["dark"],
                 vertices=32, parent=root)
        strut("Curved gimbal support outline", (x + sign * .003, y, z),
              (x + sign * .008, y + .013, z + .026),
              .008, .008, mats["panel"] if mini else mats["dark"], root)
    box("Recess behind camera", (0, y + .020, z + .017),
        (width + .014, .018, .040), mats["dark"], bevel=.006, parent=root)


def vents(name, centre, width, depth, count, mats, root):
    x, y, z = centre
    box(name + " dark recess", centre, (width, depth, .0006),
        mats["dark"], bevel=min(depth * .35, .003), parent=root)
    for i in range(count):
        xx = x - width / 2 + width * (i + .5) / count
        box(name + " moulded fin", (xx, y, z + .0002),
            (.0008, depth * .87, .0006), mats["dark"], bevel=.0002, parent=root)


def _blade(name, radius, phase, handedness, mat, rotor):
    # Outline judged against product photographs, not an aerodynamic profile.
    profile = [(.006, .004, 0), (.020, .008, -.001),
               (.045, .010, -.003), (.075, .009, -.006),
               (.096, .0065, -.009), (.112, .0038, -.011),
               (.1195, .0011, -.012)]
    ratio = radius / .1195
    vertices = []
    for radial, half_width, sweep in profile:
        for i in range(8):
            angle = math.tau * i / 8
            xx = radial * ratio
            yy = (sweep + half_width * math.cos(angle)) * handedness * ratio
            zz = .0009 * math.sin(angle) * ratio + yy * handedness * .09
            vertices.append((xx * math.cos(phase) - yy * math.sin(phase),
                             xx * math.sin(phase) + yy * math.cos(phase), zz))
    faces = [tuple(reversed(range(8)))]
    for row in range(len(profile) - 1):
        faces.extend((row * 8 + i, row * 8 + (i + 1) % 8,
                      (row + 1) * 8 + (i + 1) % 8, (row + 1) * 8 + i)
                     for i in range(8))
    faces.append(tuple((len(profile) - 1) * 8 + i for i in range(8)))
    return mesh(name, vertices, faces, mat, smooth=True, parent=rotor)


def rotors(positions, radius, mats, root, mini=False):
    moving = {}
    orange = mats["warning"].copy()
    orange.name = "Compact DJI orange propeller tips"
    orange.diffuse_color = (.75, .20, .025, 1)
    orange.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (
        .75, .20, .025, 1)
    motor_radius = .011 if mini else .0165
    for index, (key, point) in enumerate(positions.items()):
        x, y, z = point
        cylinder("Closed motor housing", (x, y, z - .024), (x, y, z - .005),
                 motor_radius, mats["metal"] if mini else mats["dark"],
                 vertices=32, parent=root)
        for zz in (z - .022, z - .006):
            cylinder("Motor casing seam", (x, y, zz), (x, y, zz + .001),
                     motor_radius * 1.015, mats["dark"], vertices=32, parent=root)
        cylinder("Closed motor crown", (x, y, z - .005), (x, y, z - .0018),
                 motor_radius * .52, mats["dark"], vertices=24, parent=root)
        rotor = bpy.data.objects.new(key, None)
        bpy.context.collection.objects.link(rotor)
        rotor.parent = root
        rotor.location = point
        rotor.rotation_euler.z = (.6 if index % 2 else -.6)
        rotor["axis"] = "y"
        rotor["visual_propeller_diameter_m"] = radius * 2
        for phase in (0, math.pi):
            blade = _blade("Swept two-blade propeller", radius, phase,
                           1 if index in (0, 3) else -1, mats["rubber"], rotor)
            blade.data.materials.append(orange)
            for face in blade.data.polygons:
                if face.index >= 41:
                    face.material_index = 1
        cylinder("Propeller hub", (0, 0, -.002), (0, 0, .0045),
                 motor_radius * .63, mats["dark"], vertices=24, parent=rotor)
        for xx in (-.004, .004):
            cylinder("Propeller attachment cap", (xx, 0, .0045), (xx, 0, .005),
                     .0013 if mini else .0019, mats["metal"], vertices=12, parent=rotor)
        moving[key] = rotor
    return moving


def status_lights(positions, mats, root, mini=False):
    for key, (x, y, z) in positions.items():
        if "_f" not in key:
            continue
        box("Arm status window", (x, y - (.010 if mini else .015), z - .028),
            (.004, .0015, .008), mats["glass"], bevel=.001, parent=root)


def underside(x, y, z, mats, root):
    for sign in (-1, 1):
        cylinder("Downward vision bezel", (sign * x, y, z),
                 (sign * x, y, z - .002), .006,
                 mats["dark"], vertices=24, parent=root)
        sphere("Downward vision glass", (sign * x, y, z - .002),
               (.004, .004, .001), mats["glass"], root)

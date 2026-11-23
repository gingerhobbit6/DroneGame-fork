"""Original cosmetic parts for a parked F700 and representative trailer.

All shapes are approximate exterior artwork. There are no flight, capture,
charging or mechanical definitions in this module.
"""

import math

import bpy
from mathutils import Vector

from apache_primitives import box, cylinder, mesh, tube


def material(name, colour, roughness=.5, metallic=0):
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    result.diffuse_color = (*colour, 1)
    shader = result.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*colour, 1)
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Metallic'].default_value = metallic
    return result


def beam(name, a, b, width, depth, mat, root):
    start, end = Vector(a), Vector(b)
    obj = box(name, (start + end) / 2, (width, depth, (end - start).length),
              mat, bevel=min(width, depth) * .12, parent=root)
    obj.rotation_euler = (end - start).to_track_quat('Z', 'Y').to_euler()
    return obj


def flat_cylinder(name, a, b, radius, mat, root, vertices=32, radius2=None):
    obj = cylinder(name, a, b, radius, mat, vertices=vertices,
                   radius2=radius2, parent=root)
    for face in obj.data.polygons:
        if len(face.vertices) > 4:
            face.use_smooth = False
    return obj


def prism(name, outline, z_low, z_high, mat, root, bevel=.006):
    count = len(outline)
    vertices = [(x, y, z) for z in (z_low, z_high) for x, y in outline]
    faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
    faces += [(i, (i + 1) % count, (i + 1) % count + count, i + count)
              for i in range(count)]
    return mesh(name, vertices, faces, mat, bevel=bevel, parent=root)


def _outward_faces(vertices, faces):
    """Orient closed artist shells before saving the editable Blender source."""
    volume = 0
    for face in faces:
        a = vertices[face[0]]
        for i in range(1, len(face) - 1):
            b, c = vertices[face[i]], vertices[face[i + 1]]
            volume += sum(a[j] * (b[(j + 1) % 3] * c[(j + 2) % 3]
                          - b[(j + 2) % 3] * c[(j + 1) % 3]) for j in range(3))
    return [tuple(reversed(face)) for face in faces] if volume < 0 else faces


def _ring(name, profile, mat, root, count=48):
    vertices = [(x, radius * math.sin(i * math.tau / count),
                 radius * math.cos(i * math.tau / count))
                for x, radius in profile for i in range(count)]
    faces = []
    for row in range(len(profile)):
        other = (row + 1) % len(profile)
        faces += [(row * count + i, row * count + (i + 1) % count,
                   other * count + (i + 1) % count, other * count + i)
                  for i in range(count)]
    return mesh(name, vertices, _outward_faces(vertices, faces), mat, smooth=True, parent=root)


def trailer_wheel(name, position, side, mats, silver, root, moving=True):
    """Only these display wheel pivots move; they rotate around local X."""
    pivot = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent = root
    pivot.location = position
    if moving:
        pivot['axis'] = 'x'
    profile = [(-.084, .151), (-.096, .199), (-.089, .246), (-.067, .265),
               (.067, .265), (.089, .246), (.096, .199), (.084, .151)]
    _ring('Rounded trailer tyre', profile, mats['rubber'], pivot)
    for i in range(40):
        a = i * math.tau / 40
        for lane in (-1, 1):
            tread = box('Fine tyre tread', (lane * .037,
                        .263 * math.sin(a), .263 * math.cos(a)),
                        (.063, .024, .004), mats['rubber'], bevel=0, parent=pivot)
            tread.rotation_euler.x = -a
    face = side * .094
    flat_cylinder('Pressed steel wheel face', (face - side * .025, 0, 0),
                  (face, 0, 0), .165, silver, pivot, vertices=48)
    _ring('Rolled wheel rim', [(face, .15), (face + side * .005, .166),
          (face + side * .012, .166), (face + side * .012, .151)], silver, pivot)
    flat_cylinder('Closed wheel hub', (face, 0, 0), (face + side * .03, 0, 0),
                  .047, silver, pivot, vertices=24)
    for i in range(4):
        a = i * math.tau / 4
        y, z = .077 * math.cos(a), .077 * math.sin(a)
        flat_cylinder('Wheel nut', (face, y, z), (face + side * .012, y, z),
                      .010, mats['metal'], pivot, vertices=6)
        y, z = .128 * math.cos(a + .45), .128 * math.sin(a + .45)
        flat_cylinder('Wheel-face dark recess', (face, y, z),
                      (face + side * .001, y, z), .013, mats['dark'], pivot, vertices=12)
    return pivot


def mudguard(side, mat, root):
    """Thin closed semicircular mudguard outside the trailer side panel."""
    vertices, count = [], 25
    for x in (side * .727, side * .969):
        for radius in (.307, .324):
            for i in range(count):
                a = math.radians(-102 + 204 * i / (count - 1))
                vertices.append((x, .16 + radius * math.sin(a), .265 + radius * math.cos(a)))
    faces = []
    for i in range(count - 1):
        faces += [(i, i + 1, count + i + 1, count + i),
                  (2 * count + i, 3 * count + i, 3 * count + i + 1, 2 * count + i + 1),
                  (i, 2 * count + i, 2 * count + i + 1, i + 1),
                  (count + i, count + i + 1, 3 * count + i + 1, 3 * count + i)]
    faces += [(0, count, 3 * count, 2 * count),
              (count - 1, 3 * count - 1, 4 * count - 1, 2 * count - 1)]
    mesh('Dark curved trailer mudguard', vertices, _outward_faces(vertices, faces),
         mat, smooth=True, parent=root)


def _parked_blades(x, y, phase, mats, root):
    """Two thin cosmetic blades, directly parented and intentionally static."""
    contour = [(.025, -.014), (.075, -.026), (.20, -.024), (.267, -.007),
               (.267, .004), (.22, .016), (.08, .020), (.025, .014)]
    for opposite in (0, math.pi):
        angle = phase + opposite
        points = [(x + r * math.cos(angle) - t * math.sin(angle),
                   y + r * math.sin(angle) + t * math.cos(angle)) for r, t in contour]
        prism('Static parked rotor blade', points, .668, .674, mats['carbon'], root, .001)


def parked_f700(mats, root):
    """Photograph-led silhouette, with simplified closed payload facades."""
    outline = [(-.15, -.235), (.15, -.235), (.215, -.17), (.215, .17),
               (.15, .235), (-.15, .235), (-.215, .17), (-.215, -.17)]
    prism('F700 dark lower rim', outline, .488, .544, mats['dark'], root)
    # Faceted white shoulder and gently raised centre define the photographed cover.
    vertices = [(x * scale, y * scale, z) for scale, z in
                ((1, .542), (.98, .563), (.72, .606), (.48, .626)) for x, y in outline]
    faces = [tuple(reversed(range(8)))]
    for ring in range(3):
        faces += [(ring * 8 + i, ring * 8 + (i + 1) % 8,
                   (ring + 1) * 8 + (i + 1) % 8, (ring + 1) * 8 + i) for i in range(8)]
    faces.append(tuple(range(24, 32)))
    mesh('White angular F700 cover', vertices, faces, mats['paint'], bevel=.006, parent=root)
    for side in (-1, 1):
        box('Raised cover shoulder', (side * .13, .075, .600), (.093, .155, .045),
            mats['paint'], bevel=.012, parent=root)
        box('Black upper access patch', (side * .13, .108, .625), (.068, .073, .010),
            mats['dark'], bevel=.006, parent=root)
    flat_cylinder('Rear upper round cover', (0, .17, .612), (0, .17, .634),
                  .065, mats['dark'], root, vertices=40)
    for side in (-1, 1):
        for x, y, attach_y, phase in [(.49, -.535, -.15, .12), (.715, 0, 0, .04),
                                      (.49, .535, .15, -.12)]:
            start, end = (side * .19, attach_y, .535), (side * x, y, .568)
            cylinder('Dark carbon arm', start, end, .019, mats['carbon'], parent=root, vertices=20)
            vector = Vector(end) - Vector(start)
            for fraction in (.02, .16, .88):
                a = Vector(start) + vector * fraction
                b = a + vector.normalized() * .032
                cylinder('External arm clamp', a, b, .024, mats['dark'], parent=root, vertices=16)
            flat_cylinder('Motor lower saddle', (side * x, y, .551), (side * x, y, .585),
                          .050, mats['dark'], root)
            flat_cylinder('Motor casing', (side * x, y, .58), (side * x, y, .648),
                          .041, mats['dark'], root)
            for z in (.601, .613, .625):
                flat_cylinder('Motor shallow exterior ring', (side * x, y, z),
                              (side * x, y, z + .003), .042, mats['carbon'], root)
            flat_cylinder('Static rotor hub', (side * x, y, .645), (side * x, y, .679),
                          .021, mats['dark'], root, vertices=24)
            _parked_blades(side * x, y, phase * side, mats, root)
        # One tall leg per side and a fore-aft skid, as in the product side view.
        cylinder('Tall splayed landing leg', (side * .205, .07, .50),
                 (side * .35, .07, .03), .014, mats['carbon'], parent=root, vertices=20)
        cylinder('Long landing skid', (side * .35, -.29, .014),
                 (side * .35, .40, .014), .013, mats['carbon'], parent=root, vertices=20)
        for y in (-.29, .40):
            cylinder('Skid rubber end sleeve', (side * .35, y - .022, .014),
                     (side * .35, y + .022, .014), .017, mats['rubber'], parent=root)
        width, height = (.090, .110) if side < 0 else (.117, .142)
        box('Closed underbody module', (side * .145, -.14, .350), (width, .13, height),
            mats['dark'], bevel=.014, parent=root)
        box('Sealed lower module front', (side * .145, -.212, .342),
            (width + .010, .018, height + .009),
            mats['dark'], bevel=.012, parent=root)
        beam('Exterior module hanger', (side * .145, -.11, .49),
             (side * .145, -.11, .40), .026, .032, mats['dark'], root)
    box('Closed rear equipment casing', (0, .14, .445), (.255, .15, .10),
        mats['dark'], bevel=.014, parent=root)
    box('Front sensor facade', (0, -.231, .373), (.108, .031, .269),
        mats['metal'], bevel=.010, parent=root)
    for z, mat in ((.435, mats['foam']), (.292, mats['panel'])):
        box('Opaque sensor-face insert', (0, -.249, z), (.086, .008, .086),
            mat, bevel=.009, parent=root)
    for z in (.348, .358, .368, .378):
        box('Shallow face ridge', (0, -.251, z), (.096, .006, .003),
            mats['dark'], bevel=.001, parent=root)
    cylinder('Short external aerial', (.51, .01, .545), (.51, .01, .393),
             .0025, mats['dark'], parent=root, vertices=10)

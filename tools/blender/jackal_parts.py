"""Original visible wheels, padded seats and closed panels for the Jackal study."""

import math

import bpy

from apache_primitives import box, cylinder as primitive_cylinder, mesh, tube
from hilux_parts import material, revolve


def cylinder(*args, **kwargs):
    """Smooth round sides while retaining flat closed end faces."""
    obj = primitive_cylinder(*args, **kwargs)
    for polygon in obj.data.polygons:
        if len(polygon.vertices) > 4:
            polygon.use_smooth = False
    return obj


def panel(name, points, offset, mat, root, bevel=.006):
    """Give an external outline a shallow, closed thickness."""
    count = len(points)
    vertices = points + [tuple(p[i] + offset[i] for i in range(3)) for p in points]
    faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
    faces += [(i, (i+1) % count, (i+1) % count + count, i + count)
              for i in range(count)]
    return mesh(name, vertices, faces, mat, bevel=bevel, parent=root)


def side_panel(name, side, x, outline, mat, root, width=.045):
    return panel(name, [(side*x, y, z) for y, z in outline],
                 (-side*width, 0, 0), mat, root)


def hoop(name, y, base, top, half_width, mat, root, radius=.045):
    """A rounded open cabin hoop, fixed to the body at both lower ends."""
    corner = .14
    points = [(-half_width, y, base), (-half_width, y, top-corner)]
    for i in range(1, 9):
        angle = math.pi - i * math.pi / 16
        points.append((-half_width+corner+corner*math.cos(angle), y,
                       top-corner+corner*math.sin(angle)))
    points.append((half_width-corner, y, top))
    for i in range(1, 9):
        angle = math.pi/2 - i * math.pi / 16
        points.append((half_width-corner+corner*math.cos(angle), y,
                       top-corner+corner*math.sin(angle)))
    points.append((half_width, y, base))
    tube(name, points, radius, mat, root)


def face_disc(name, x, y, z, radius, mat, root, depth=.015):
    return cylinder(name, (x, y+depth, z), (x, y, z), radius,
                    mat, vertices=32, parent=root)


def wheel(name, centre, side, mats, root):
    """Independent local-X wheel with an original cosmetic off-road tread."""
    pivot = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent, pivot.location = root, centre
    pivot["axis"] = "x"
    profile = [(-.175,.285),(-.188,.34),(-.187,.43),(-.166,.505),
               (-.125,.536),(.125,.536),(.166,.505),(.187,.43),
               (.188,.34),(.175,.285),(.155,.273),(-.155,.273)]
    revolve("Jackal rounded tyre sidewall", profile, mats["rubber"], pivot)
    vertices, faces = [], []
    for row in range(36):
        angle = row * math.tau / 36
        for side_lane in (-1, 1):
            start = len(vertices)
            for radius in (.529, .550):
                for x, tangent in [(side_lane*.012,-.029),(side_lane*.157,-.003),
                                   (side_lane*.157,.051),(side_lane*.012,.027)]:
                    a = angle + tangent / radius
                    vertices.append((x, radius*math.sin(a), radius*math.cos(a)))
            faces += [tuple(start+i for i in face) for face in
                      [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),
                       (2,3,7,6),(3,0,4,7)]]
    mesh("Jackal chunky tread relief", vertices, faces, mats["rubber"],
         bevel=.003, parent=pivot)
    cylinder("Jackal closed tan wheel dish", (side*.164,0,0),(side*.193,0,0),
             .294, mats["paint"], vertices=64, parent=pivot)
    revolve("Jackal raised rim lip", [(side*.188,.283),(side*.201,.289),
            (side*.207,.278),(side*.197,.265)], mats["panel"], pivot)
    cylinder("Jackal dark hub surround",(side*.193,0,0),(side*.204,0,0),
             .151,mats["dark"],vertices=40,parent=pivot)
    cylinder("Jackal closed centre hub",(side*.204,0,0),(side*.224,0,0),
             .115,mats["dark"],vertices=32,parent=pivot)
    for i in range(10):
        angle = i * math.tau / 10
        y,z = .212*math.sin(angle), .212*math.cos(angle)
        cylinder("Jackal wheel nut",(side*.194,y,z),(side*.205,y,z),
                 .012,mats["metal"],vertices=6,parent=pivot)
    for i in range(12):
        angle = i * math.tau / 12
        y,z = .130*math.sin(angle), .130*math.cos(angle)
        cylinder("Jackal shallow hub fixing",(side*.204,y,z),(side*.209,y,z),
                 .005,mats["metal"],vertices=6,parent=pivot)
    return pivot


def seat(x, y, mats, root, fabric):
    """Simplified visible cushions and frame, without hidden seat mechanisms."""
    box("Jackal seat closed pedestal",(x,y,1.035),(.36,.43,.31),
        mats["dark"],bevel=.025,parent=root)
    box("Jackal padded seat base",(x,y,1.225),(.48,.53,.12),
        fabric,bevel=.045,parent=root)
    back = box("Jackal padded seat back",(x,y+.205,1.545),(.48,.14,.61),
               fabric,bevel=.048,parent=root)
    back.rotation_euler.x = -.10
    outline = [(x-.24,y+.225,1.76),(x+.24,y+.225,1.76),
               (x+.16,y+.245,2.02),(x-.16,y+.245,2.02)]
    panel("Jackal tapered head cushion",outline,(0,.11,0),fabric,root,.032)
    for dx in (-.16,.16):
        tube("Jackal visible seat belt",[(x+dx,y+.150,1.77),
             (x+dx,y+.120,1.48),(x+dx,y-.12,1.29)],.012,mats["dark"],root)
    box("Jackal seat belt buckle",(x+.16,y-.12,1.29),(.045,.04,.035),
        mats["metal"],bevel=.005,parent=root)


def finishes():
    """Colour-only original materials; no source photograph is embedded."""
    return {
        "seat": material("Jackal muted tan seat fabric",(.30,.27,.20),.88),
        "lamp": material("Jackal pale headlamp face",(.48,.55,.56),.22,.25),
        "red": material("Jackal red rear reflector",(.36,.016,.011),.28),
    }

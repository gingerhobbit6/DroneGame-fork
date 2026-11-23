"""Static AS3 exterior and closed support for the representative Merops Hilux.

The white product appearance follows Perennial Autonomy imagery. The Hilux
carrier is representative; NATO's photographed 2025 pickup is a Ford Ranger.
"""

import math

from apache_primitives import box, cylinder, mesh, tube
from hilux_mount_parts import closed_case, group
from hilux_parts import material


def _body(mats, root):
    sections = [(-.535, .023, .027), (-.50, .070, .047),
                (-.40, .103, .054), (-.20, .108, .056),
                (.20, .105, .055), (.40, .087, .047), (.485, .055, .035)]
    count = 32
    vertices = []
    for y, width, height in sections:
        for index in range(count):
            angle = index * math.tau / count
            x, z = math.cos(angle), math.sin(angle)
            vertices.append((width * math.copysign(abs(x) ** .65, x), y,
                             height * math.copysign(abs(z) ** .72, z)))
    faces = [tuple(range(count))]
    for row in range(len(sections) - 1):
        for index in range(count):
            nxt = (index + 1) % count
            faces.append((row * count + index, (row + 1) * count + index,
                          (row + 1) * count + nxt, row * count + nxt))
    faces.append(tuple(reversed([(len(sections) - 1) * count + i for i in range(count)])))
    mesh("AS3 rounded wide closed fuselage", vertices, faces, mats["paint"],
         bevel=.006, smooth=True, parent=root)
    box("AS3 closed dorsal panel", (0, .080, .056), (.132, .205, .004),
        mats["panel"], .018, root)
    box("AS3 top vent impression", (0, .151, .060), (.074, .035, .003),
        mats["dark"], .005, root)
    for index in range(8):
        box("AS3 fine top vent divider", (-.030 + index * .0085, .151, .062),
            (.0015, .033, .002), mats["panel"], .0005, root)
    box("AS3 dorsal inset", (0, .038, .060), (.041, .033, .003), mats["dark"], .004, root)
    box("AS3 opaque nose aperture", (0, -.539, -.006), (.027, .006, .018),
        mats["glass"], .004, root)
    for side in (-1, 1):
        tube("AS3 forward panel seam", [(side * .075, -.402, .038),
             (side * .061, -.420, .043), (0, -.428, .047)], .0007, mats["seam"], root)


def _fin(name, polygon, normal, thickness, mat, root):
    vertices = [tuple(p[i] + normal[i] * offset for i in range(3))
                for offset in (-thickness / 2, thickness / 2) for p in polygon]
    count = len(polygon)
    faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
    faces += [(i, (i + 1) % count, (i + 1) % count + count, i + count)
              for i in range(count)]
    mesh(name, vertices, faces, mat, bevel=.003, parent=root)


def _wings(mats, root):
    for side in (-1, 1):
        _fin("AS3 forward transverse wing", [(side * .08, -.225, 0),
             (side * .475, -.205, 0), (side * .475, -.092, 0), (side * .08, -.082, 0)],
             (0, 0, 1), .012, mats["paint"], root)
        _fin("AS3 vertical wing endplate", [(side * .475, -.240, -.110),
             (side * .475, -.240, .104), (side * .475, -.195, .142),
             (side * .475, -.073, .112), (side * .475, -.065, -.080),
             (side * .475, -.105, -.128)], (1, 0, 0), .012, mats["paint"], root)
        tube("AS3 wing trailing seam", [(side * .112, -.094, .007),
             (side * .455, -.104, .007)], .0012, mats["seam"], root)
    for angle in [math.radians(value) for value in (45, 135, 225, 315)]:
        radial = (math.cos(angle), 0, math.sin(angle))
        polygon = [(radial[0] * radius, y, radial[2] * radius)
                   for radius, y in [(.068, .245), (.32, .245), (.32, .485), (.060, .475)]]
        _fin("AS3 canted cruciform tail surface", polygon,
             (-radial[2], 0, radial[0]), .007, mats["paint"], root)
    cylinder("AS3 closed pusher housing", (0, .466, 0), (0, .523, 0),
             .032, mats["dark"], vertices=28, parent=root)
    for side in (-1, 1):
        _fin("AS3 stopped pusher blade", [(side * .015, .530, -.010),
             (side * .090, .530, -.024), (side * .177, .530, -.009),
             (side * .180, .530, .004), (side * .070, .530, .016),
             (side * .015, .530, .010)], (0, 1, 0), .003, mats["dark"], root)
    cylinder("AS3 pusher hub cap", (0, .524, 0), (0, .540, 0),
             .016, mats["dark"], vertices=20, radius2=.010, parent=root)


def merops_assembly(mats, root):
    """Add a fixed visual aircraft and sealed, non-functional support."""
    support = dict(mats)
    support["paint"] = material("Merops support cool grey", (.24, .27, .28), .62)
    box("Merops representative bed plinth", (0, 1.73, .879), (.76, 1.09, .13),
        support["paint"], .035, root)
    box("Merops closed support pedestal", (0, 1.70, 1.28), (.25, .27, .72),
        support["paint"], .028, root)
    assembly = group("Merops fixed visual support", root, (0, 1.78, 1.70),
                     (math.radians(-24), 0, math.pi))
    box("Merops sealed launch-support exterior", (0, 0, 0), (.18, 1.28, .16),
        support["paint"], .035, assembly)
    box("Merops dark upper cradle surface", (0, 0, .084), (.13, 1.08, .012),
        mats["dark"], .009, assembly)
    for y in (-.19, .30):
        box("Merops fixed visual saddle", (0, y, .100), (.19, .075, .054),
            support["paint"], .014, assembly)
    aircraft = group("AS3 static display aircraft", assembly, (0, 0, .182))
    aircraft_mats = dict(mats)
    aircraft_mats["paint"] = material("AS3 off-white shell", (.76, .77, .74), .58)
    aircraft_mats["panel"] = material("AS3 panel grey", (.61, .63, .61), .62)
    _body(aircraft_mats, aircraft)
    _wings(aircraft_mats, aircraft)
    closed_case("Merops closed transport case", (-.49, 1.69, 1.005),
                (.33, .72, .38), mats, root)

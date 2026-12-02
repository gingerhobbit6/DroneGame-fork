"""Closed exterior equipment shapes inferred from manufacturer photographs.

These are visual shells only. Decorative caps and cover positions contain no
RF construction, wiring, internal components or operational mounting data.
"""

import math

from apache_primitives import box, cylinder, label, tube
from hilux_parts import material


def flat_cylinder(name, a, b, radius, mat, root, radius2=None):
    """Keep closed end faces flat while smoothing the cylindrical wall."""
    obj = cylinder(name, a, b, radius, mat, vertices=24,
                   radius2=radius2, parent=root)
    for polygon in obj.data.polygons:
        if len(polygon.vertices) > 4:
            polygon.use_smooth = False
    return obj


def covered_aerial(name, xy, base, height, radius, mats, root):
    """A solid external cover, with an opaque foot and rounded cap."""
    x, y = xy
    flat_cylinder(name + " opaque mounting foot", (x, y, base),
                  (x, y, base + .025), radius * 1.3, mats["dark"], root)
    flat_cylinder(name + " lower collar", (x, y, base + .020),
                  (x, y, base + .055), radius * 1.12, mats["paint"], root)
    flat_cylinder(name + " closed cover", (x, y, base + .045),
                  (x, y, base + height - .008), radius, mats["paint"], root,
                  radius2=radius * .91)
    flat_cylinder(name + " closed end cap", (x, y, base + height - .009),
                  (x, y, base + height), radius * .91, mats["paint"], root,
                  radius2=radius * .78)


def jupiter_enclosure(xy, bottom, mats, root):
    """Approximate 0.33 W, 0.25 D, 0.30 H m closed Jupiter enclosure.

The catalogue lists these three dimensions without an axis convention.
Their orientation here is inferred from the product photograph.
"""
    x, y = xy
    width, depth, height = .33, .25, .30
    box("Jupiter closed rugged enclosure", (x, y, bottom + height / 2),
        (width, depth, height), mats["paint"], bevel=.004, parent=root)
    for side in (-1, 1):
        box("Jupiter shallow side reinforcement", (x + side * .166, y, bottom + .15),
            (.004, .235, .285), mats["panel"], bevel=.002, parent=root)
        for offset in (-.072, .072):
            points = [(x + side * .169, y + offset - .025, bottom + .035),
                      (x + side * .169, y + offset + .025, bottom + .15),
                      (x + side * .169, y + offset - .025, bottom + .265)]
            tube("Jupiter cosmetic side rib", points, .0018, mats["seam"], root)
        box("Jupiter closed bottom runner", (x + side * .135, y, bottom - .010),
            (.035, .26, .024), mats["paint"], bevel=.003, parent=root)
    box("Jupiter ribbed top cover", (x, y, bottom + .302),
        (.334, .254, .007), mats["paint"], bevel=.002, parent=root)
    for offset in (-.085, 0, .085):
        tube("Jupiter shallow top chevron", [(x - .145, y + offset, bottom + .306),
             (x, y + offset + .032, bottom + .306),
             (x + .145, y + offset, bottom + .306)], .0014, mats["seam"], root)
    face = y + depth / 2
    # Viewed from +Y, positive X is the photograph's left-hand control column.
    box("Jupiter control fascia", (x + .127, face + .003, bottom + .154),
        (.050, .004, .268), mats["dark"], bevel=.002, parent=root)
    colours = [material("Jupiter unlit green marking", (.025, .24, .06), .65),
               material("Jupiter unlit blue marking", (.025, .08, .25), .65),
               mats["marking_red"], mats["warning"]]
    for index, mat in enumerate(colours):
        box("Jupiter coloured fascia marking", (x + .127, face + .006, bottom + .24 - index * .035),
            (.025, .002, .022), mat, bevel=.004, parent=root)
    for index in range(5):
        cx = x + .070 - index * .047
        box("Jupiter closed module face", (cx, face + .003, bottom + .15),
            (.045, .004, .286), mats["panel"], bevel=.0015, parent=root)
        box("Jupiter opaque module label", (cx - .009, face + .006, bottom + .211),
            (.018, .002, .100), mats["dark"], bevel=.001, parent=root)
        for row in range(18):
            z = bottom + .036 + row * .012
            slot_width = .035 if z < bottom + .146 else .012
            slot_x = cx if z < bottom + .146 else cx + .013
            box("Jupiter closed decorative vent slot", (slot_x, face + .006, z),
                (slot_width, .002, .0035), mats["dark"], bevel=.001, parent=root)
        for z in (bottom + .016, bottom + .282):
            flat_cylinder("Jupiter cosmetic face fixing", (cx, face + .004, z),
                          (cx, face + .008, z), .0032, mats["metal"], root)
    label("Jupiter identity marking", "JUPITER", (x + .127, face + .008, bottom + .052),
          .008, mats["foam"], (math.pi / 2, 0, math.pi), root)
    flat_cylinder("Jupiter opaque external cap", (x + .127, face + .004, bottom + .025),
                  (x + .127, face + .014, bottom + .025), .009, mats["metal"], root)


def sensofusion_enclosure(xy, bottom, mats, root):
    """Photo-proportioned black enclosure and eight unequal olive covers.

No physical dimensions are published on the selected manufacturer page.
The chosen 0.60 W by 0.18 D by 0.48 H m case is an artistic scale estimate.
"""
    x, y = xy
    width, depth, height = .60, .18, .48
    box("Sensofusion closed black enclosure", (x, y, bottom + height / 2),
        (width, depth, height), mats["dark"], bevel=.018, parent=root)
    for side in (-1, 1):
        face = y + side * .088
        for index in range(68):
            box("Sensofusion shallow vertical exterior fin",
                (x - .282 + index * .0084, face, bottom + .263),
                (.0035, .015, .406), mats["carbon"], bevel=.001, parent=root)
        box("Sensofusion lower opaque fascia", (x, y + side * .092, bottom + .038),
            (.56, .006, .048), mats["rubber"], bevel=.009, parent=root)
        for index in range(7):
            flat_cylinder("Sensofusion unlit status marking",
                          (x - .12 + index * .04, y + side * .094, bottom + .038),
                          (x - .12 + index * .04, y + side * .097, bottom + .038),
                          .0024, mats["metal"], root)
    box("Sensofusion closed top cover", (x, y, bottom + .476),
        (.608, .19, .016), mats["dark"], bevel=.007, parent=root)
    # Only the varied silhouette is inferred. This is not an RF array drawing.
    covers = [(-.250, .042, .155, .017), (-.216, -.043, .310, .021),
              (-.122, .015, .650, .031), (-.092, -.049, .190, .018),
              (.105, .040, .520, .020), (.139, -.045, .190, .021),
              (.214, .030, .410, .022), (.261, -.044, .145, .019)]
    base = bottom + .484
    for index, (dx, dy, length, radius) in enumerate(covers):
        covered_aerial(f"Sensofusion exterior cover {index + 1}", (x + dx, y + dy),
                       base, length, radius, mats, root)
        flat_cylinder("Sensofusion plain identification band",
                      (x + dx, y + dy, base + .055),
                      (x + dx, y + dy, base + .078), radius * 1.015,
                      mats["foam"], root)

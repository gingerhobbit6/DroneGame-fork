"""Giraffe 1X photographic radar exterior on a representative Hilux carrier.

Saab's photographed pickup is not asserted to be this Hilux. The existing
original Hilux artwork provides a reusable game carrier; Saab photographs
guide the fixed external housing and pedestal. No radar internals or scan
animation. Metres, nose -Y, up +Z; four road-wheel pivots around local X.
"""

import math

from apache_primitives import box, cylinder, mesh, tube
from hilux_parts import material
from hilux_vehicle import build_hilux
from skysabre_parts import side_solid


def _radar_materials(mats):
    result = dict(mats)
    result["radar"] = material("Giraffe 1X matte olive exterior", (.14, .18, .095), .66)
    result["radar_panel"] = material("Giraffe 1X darker olive panels", (.105, .14, .073), .70)
    result["radar_edge"] = material("Giraffe 1X exterior seam", (.052, .070, .040), .77)
    return result


def _pedestal(mats, root):
    box("Radar mounting pallet inside pickup bed", (0, 1.66, .866), (1.02, 1.24, .10),
        mats["dark"], bevel=.02, parent=root)
    outline = [(1.04, .915), (2.11, .915), (2.34, 1.31),
               (2.44, 1.76), (2.14, 1.89), (1.04, 1.89)]
    side_solid("Giraffe closed angular pedestal enclosure", outline, 0, 1.06,
               mats["radar"], root, .04)
    for side in (-1, 1):
        x = side * .541
        side_solid("Pedestal side panel seal", [(1.12, 1.01), (2.05, 1.01),
                   (2.26, 1.36), (2.31, 1.70), (2.10, 1.80), (1.12, 1.80)],
                   x, .014, mats["radar_edge"], root, .012)
        side_solid("Pedestal closed side panel", [(1.16, 1.05), (2.02, 1.05),
                   (2.22, 1.38), (2.27, 1.68), (2.08, 1.76), (1.16, 1.76)],
                   x + side * .009, .012, mats["radar_panel"], root, .015)
        tube("Raised external pedestal panel rib", [(x + side * .022, 1.18, 1.58),
             (x + side * .022, 1.77, 1.53), (x + side * .022, 2.13, 1.60)],
             .023, mats["radar"], root)
        for y, z in ((1.15, 1.08), (1.15, 1.73), (2.07, 1.72), (2.01, 1.08)):
            cylinder("Pedestal visible panel fastener", (x + side * .018, y, z),
                     (x + side * .026, y, z), .013, mats["metal"], vertices=8, parent=root)
        box("Closed pedestal handle", (x + side * .025, 2.13, 1.80), (.05, .17, .045),
            mats["dark"], bevel=.012, parent=root)
    box("Fixed upper pedestal cover", (0, 1.66, 1.95), (.65, .69, .16),
        mats["radar_panel"], bevel=.04, parent=root)
    # Static exterior support bars only, with no articulated operating mechanism.
    for side in (-1, 1):
        tube("Fixed radar support strut", [(side * .28, 1.20, 1.91),
             (side * .28, 1.58, 2.20), (side * .28, 1.91, 2.20)],
             .055, mats["dark"], root)
    box("Radar fixed mounting plate", (0, 1.63, 2.21), (.71, .60, .065),
        mats["radar_panel"], bevel=.018, parent=root)
    cylinder("Closed radar bearing-shaped cover", (0, 1.63, 2.23), (0, 1.63, 2.43),
             .245, mats["dark"], vertices=40, parent=root)
    for z in (2.25, 2.40):
        cylinder("Closed bearing cover rim", (0, 1.63, z), (0, 1.63, z + .023),
                 .276, mats["radar_panel"], vertices=40, parent=root)
    for index in range(8):
        angle = index * math.tau / 8
        x, y = .255 * math.cos(angle), 1.63 + .255 * math.sin(angle)
        cylinder("Exterior mounting-ring fastener", (x, y, 2.422), (x, y, 2.434),
                 .012, mats["metal"], vertices=8, parent=root)
    tube("Closed outside cable silhouette", [(.28, 1.96, 1.79), (.31, 2.00, 2.08),
         (.20, 1.85, 2.26), (.17, 1.72, 2.36)], .018, mats["rubber"], root)


def head_surface():
    """Closed faceted radar shroud, with rounded corners supplied by bevel."""
    outline = [(-.62, 2.43), (.62, 2.43), (.70, 2.50), (.64, 3.04),
               (.56, 3.11), (-.56, 3.11), (-.64, 3.04), (-.70, 2.50)]
    count = len(outline)
    vertices = [(x, y, z) for y in (1.38, 1.86) for x, z in outline]
    faces = [tuple(range(count)), tuple(reversed(range(count, count * 2)))]
    faces += [(i, count + i, count + (i + 1) % count, (i + 1) % count)
              for i in range(count)]
    return vertices, faces


def _head(mats, root):
    vertices, faces = head_surface()
    mesh("Giraffe 1X closed faceted radar head", vertices, faces, mats["radar"],
         bevel=.035, parent=root)
    # The smooth front remains opaque, as in Saab's exposed-head photograph.
    box("Radar head rear panel seal", (0, 1.87, 2.76), (1.10, .015, .48),
        mats["radar_edge"], bevel=.04, parent=root)
    box("Radar head closed rear panel", (0, 1.883, 2.76), (1.06, .015, .44),
        mats["radar_panel"], bevel=.035, parent=root)
    for side in (-1, 1):
        # Short moulded edge details stay on the exterior, without apertures.
        for z, x in ((2.57, .695), (2.77, .671), (2.96, .648)):
            box("Radar shroud moulded side edge", (side * x, 1.63, z), (.035, .37, .045),
                mats["radar_panel"], bevel=.012, parent=root)
        box("Upper shroud closed fastening pad", (side * .47, 1.62, 3.113), (.12, .21, .018),
            mats["radar_panel"], bevel=.009, parent=root)
        for y in (1.55, 1.69):
            cylinder("Upper shroud external fastener", (side * .47, y, 3.123),
                     (side * .47, y, 3.130), .011, mats["metal"], vertices=8, parent=root)


def build_giraffe(mats, root):
    """Assemble the representative pickup and fixed photographed radar exterior."""
    moving = build_hilux(mats, root)
    mats = _radar_materials(mats)
    _pedestal(mats, root)
    _head(mats, root)
    root["configuration"] = "Giraffe 1X exterior on representative Hilux carrier, not the photographed Amarok."
    root["exterior_only"] = True
    return moving

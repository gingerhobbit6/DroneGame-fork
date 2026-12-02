"""Original Mk3 exterior on its photographed ISO 1D pallet, in metres.

Nose -Y, up Z, support pads on Z=0. All equipment is fixed cosmetic geometry;
there are no weapon internals, moving mechanisms, operating logic or wheels.
"""

import math

from apache_primitives import box
from cuas_pallet_parts import (
    angled_cover, beam, bolt, closed_loft, drum, fore_point,
    optical_window,
)


def _pallet(mats, root):
    paint, panel = mats["paint"], mats["panel"]
    box("Mk3 ISO pallet lower frame", (0, 0, 0.15), (2.428, 2.988, 0.24),
        paint, 0.013, root)
    box("Mk3 pallet deck", (0, 0, 0.299), (2.35, 2.90, 0.07), panel, 0.01, root)
    for x in (-1.105, 1.105):
        for y in (-1.38, 1.38):
            box("Mk3 seated levelling pad", (x, y, 0.025), (0.22, 0.22, 0.05),
                mats["metal"], 0.008, root)
            box("Mk3 closed corner casting", (x, y, 0.18), (0.226, 0.226, 0.30),
                paint, 0.015, root)
            drum("Mk3 corner casting recess", (x, y - 0.116, 0.14),
                 (x, y - 0.12, 0.14), 0.041, mats["dark"], root, 16)
    for y, sign in ((-1.494, -1), (1.494, 1)):
        for x in (-0.58, 0.58):
            box("Mk3 closed fork recess", (x, y + sign * 0.002, 0.145),
                (0.33, 0.008, 0.095), mats["dark"], 0.005, root)
        for x in (-0.9, -0.45, 0, 0.45, 0.9):
            box("Mk3 pallet locker", (x, y - sign * 0.14, 0.365),
                (0.43, 0.29, 0.13), panel, 0.009, root)
            box("Mk3 locker inset grip", (x, y + sign * 0.009, 0.365),
                (0.13, 0.011, 0.038), mats["dark"], 0.003, root)
    for x in (-1.0, 1.0):
        for y in (-0.85, -0.25, 0.35, 0.95):
            box("Mk3 deck access plate", (x, y, 0.345), (0.28, 0.53, 0.025),
                panel, 0.008, root)
    drum("Mk3 static turntable lower", (0, -0.191, 0.32), (0, -0.191, 0.39),
         0.91, mats["dark"], root, 64)
    drum("Mk3 static turntable rim", (0, -0.191, 0.39), (0, -0.191, 0.525),
         0.88, paint, root, 64)


def _body_ring(width, front, rear, notch, z):
    return [(-width + 0.10, rear, z), (width - 0.10, rear, z),
            (width, rear - 0.20, z), (width, front, z),
            (0.32, front, z), (0.32, notch, z),
            (-0.32, notch, z), (-0.32, front, z),
            (-width, front, z), (-width, rear - 0.20, z)]


def _body(mats, root):
    closed_loft("Mk3 continuous faceted twin-cheek enclosure", [
        _body_ring(0.91, -0.98, 1.10, -0.36, 0.52),
        _body_ring(1.201, -1.32, 1.35, -0.44, 0.94),
        _body_ring(1.12, -0.78, 1.12, -0.44, 1.563),
    ], mats["paint"], root, 0.012)
    box("Mk3 closed central saddle", (0, -0.47, 0.86), (0.58, 0.75, 0.55),
        mats["dark"], 0.025, root)
    for side in (-1, 1):
        for y in (0.18, 0.78):
            for j in range(7):
                z = 1.13 + j * 0.032
                x = side * (1.201 - (z - 0.94) * 0.081 / 0.623 + 0.009)
                box("Mk3 closed side ventilation slit", (x, y, z),
                    (0.012, 0.235, 0.015), mats["seam"], 0.002, root)
        # Forward access lids follow the sloping cheeks, not a flat floating roof.
        angle = math.atan2(0.623, 0.54)
        for mat, size, offset in ((mats["seam"], (0.47, 0.35, 0.018), 0.004),
                                  (mats["panel"], (0.44, 0.32, 0.018), 0.015)):
            obj = box("Mk3 sloping cheek access cover", (side * 0.74, -1.05, 1.252 + offset),
                      size, mat, 0.006, root)
            obj.rotation_euler.x = angle
        for y in (0.23, 0.83):
            beam("Mk3 upper edge grab rail", (side * 1.075, y - 0.18, 1.594),
                 (side * 1.075, y + 0.18, 1.594), 0.018, 0.018, mats["panel"], root)
            for dy in (-0.18, 0.18):
                beam("Mk3 rail foot", (side * 1.075, y + dy, 1.56),
                     (side * 1.075, y + dy, 1.594), 0.025, 0.025, mats["panel"], root)
        for y in (-0.6, 0.0, 0.6, 0.8):
            bolt("Mk3 upper seam fastener", (side * 1.10, y, 1.56),
                 (0, 0, 1), mats, root, 0.009)
    for x in (-0.75, 0.75):
        for j in range(5):
            z = 0.63 + j * 0.034
            y = -0.98 - (z - 0.52) * 0.34 / 0.42 - 0.006
            box("Mk3 lower front vent", (x, y, z), (0.34, 0.012, 0.014),
                mats["seam"], 0.002, root)
    angle = math.atan2(0.23, 0.623)
    rear_y = 1.35 - (1.24 - 0.94) * 0.23 / 0.623
    for mat, size, offset in ((mats["seam"], (0.56, 0.018, 0.29), 0.005),
                              (mats["panel"], (0.53, 0.018, 0.26), 0.016)):
        obj = box("Mk3 sloping rear inspection cover", (0, rear_y + offset, 1.24),
                  size, mat, 0.006, root)
        obj.rotation_euler.x = angle


def _outer_barrel(mats, root):
    origin, angle = (0, -0.191, 1.15), math.radians(10)
    angled_cover("Mk3 closed tapered barrel shroud", origin,
                  [(-0.16, 0.28, 0.26), (0.72, 0.27, 0.24),
                   (2.55, 0.135, 0.10), (3.30, 0.08, 0.075)],
                  angle, mats["paint"], root)
    # The dark lower strip is a sealed exterior panel, without open mechanisms.
    for distance in (0.85, 1.35, 1.85, 2.35, 2.85):
        point = fore_point(origin, distance, angle)
        width = 0.48 - distance * 0.10
        height = (0.24 - (distance - 0.72) * 0.14 / 1.83 if distance < 2.55
                  else 0.10 - (distance - 2.55) * 0.025 / 0.75)
        obj = box("Mk3 shroud underside cosmetic rib",
                  (0, point[1] - height * math.sin(angle),
                   point[2] - height * math.cos(angle)),
                  (width, 0.028, 0.025), mats["dark"], 0.004, root)
        obj.rotation_euler.x = -angle
    drum("Mk3 solid outer muzzle shaft", fore_point(origin, 3.26, angle),
         fore_point(origin, 3.95, angle), 0.056, mats["metal"], root)
    for start, end, radius in ((3.39, 3.46, 0.089), (3.55, 3.60, 0.10),
                                (3.69, 3.94, 0.105)):
        drum("Mk3 closed external muzzle collar", fore_point(origin, start, angle),
             fore_point(origin, end, angle), radius, mats["dark"], root)
    drum("Mk3 opaque muzzle end", fore_point(origin, 3.95, angle),
         fore_point(origin, 3.953, angle), 0.044, mats["seam"], root)


def _sensor(mats, root):
    drum("Mk3 fixed sensor plinth", (0, 0.91, 1.56), (0, 0.91, 1.66),
         0.19, mats["panel"], root)
    box("Mk3 sensor neck", (0, 0.93, 1.76), (0.30, 0.26, 0.23),
        mats["panel"], 0.018, root)
    box("Mk3 closed sensor rear enclosure", (0.05, 1.03, 2.015),
        (0.65, 0.27, 0.47), mats["paint"], 0.055, root)
    drum("Mk3 circular radar rear housing", (-0.18, 0.99, 2.01),
         (-0.18, 0.755, 2.01), 0.31, mats["panel"], root, 64)
    drum("Mk3 flat circular radar face", (-0.18, 0.75, 2.01),
         (-0.18, 0.735, 2.01), 0.295, mats["paint"], root, 64)
    box("Mk3 optical sensor closed housing", (0.30, 0.92, 2.005),
        (0.29, 0.38, 0.50), mats["panel"], 0.035, root)
    optical_window("Mk3 large optical window", 0.30, 0.725, 2.09, 0.092, mats, root)
    optical_window("Mk3 lower optical window", 0.30, 0.725, 1.89, 0.054, mats, root)
    optical_window("Mk3 small optical window", 0.37, 0.725, 1.80, 0.018, mats, root)


def build_skynex(mats, root):
    """Build a fixed pallet-mounted Mk3 display asset; return no wheel pivots."""
    # The selected photograph uses consistent olive paint on lids and the EO
    # casing. Alias locally so the shared material palette is never modified.
    mats = {**mats, "panel": mats["paint"]}
    _pallet(mats, root)
    _body(mats, root)
    _outer_barrel(mats, root)
    _sensor(mats, root)
    return {}

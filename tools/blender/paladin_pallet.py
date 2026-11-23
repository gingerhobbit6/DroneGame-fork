"""Original green Terrahawk Paladin exterior on the photographed DROPS flatrack.

Metres, nose -Y, up Z and ground Z=0. Closed cosmetic equipment only: no crew,
ammunition, exposed wiring, internal mechanisms or operational simulation.
"""

import math

from apache_primitives import box
from cuas_pallet_parts import (
    angled_cover, beam, bolt, closed_loft, drum, fore_point,
    front_handle, front_panel, optical_window, side_shell,
)


def _flatrack(mats, root):
    paint, panel = mats["paint"], mats["panel"]
    # 20-foot-class carrier proportions are an art estimate, not maker dimensions.
    for x in (-1.10, 1.10):
        box("Paladin flatrack ground runner", (x, 0, 0.10), (0.18, 6.06, 0.20),
            paint, 0.012, root)
    box("Paladin closed flatrack deck", (0, 0, 0.275), (2.44, 6.06, 0.15),
        panel, 0.012, root)
    for y in (-2.96, -2.1, -1.2, -0.3, 0.6, 1.5, 2.4, 2.96):
        box("Paladin visible under-deck crossmember", (0, y, 0.16),
            (2.35, 0.10, 0.14), paint, 0.008, root)
    for x in (-1.205, 1.205):
        box("Paladin edge rail", (x, 0, 0.34), (0.03, 6.02, 0.10),
            paint, 0.006, root)
        for y in (-2.9, -1.7, -0.5, 0.7, 1.9, 2.9):
            box("Paladin closed tie-down pocket", (x * 1.009, y, 0.25),
                (0.016, 0.12, 0.05), mats["dark"], 0.004, root)
    for x in (-1.08, 1.08):
        for y in (-2.91, 2.91):
            box("Paladin corner casting", (x, y, 0.16), (0.23, 0.23, 0.26),
                paint, 0.016, root)
    # Fixed lift frame and guard silhouette, with no working lifting mechanism.
    for x in (-0.72, 0.72):
        beam("Paladin lift-frame upright", (x, 2.85, 0.35), (x, 2.85, 2.18),
             0.07, 0.07, paint, root)
        beam("Paladin lift-frame diagonal brace", (x, 1.93, 0.35),
             (x, 2.85, 1.40), 0.06, 0.06, paint, root)
    beam("Paladin lift-frame upper bar", (-0.72, 2.85, 2.18),
         (0.72, 2.85, 2.18), 0.07, 0.07, paint, root)
    beam("Paladin closed lifting crossbar", (-0.72, 2.85, 1.72),
         (0.72, 2.85, 1.72), 0.09, 0.09, mats["metal"], root)


def _front_storage(mats, root):
    for side in (-1, 1):
        box("Paladin front equipment bank", (side * 0.63, -1.90, 0.65),
            (1.10, 1.80, 0.60), mats["paint"], 0.025, root)
        for y in (-2.37, -1.46):
            x = side * 1.188
            box("Paladin side locker gasket", (x, y, 0.66),
                (0.02, 0.80, 0.48), mats["seam"], 0.008, root)
            box("Paladin side locker closed cover", (x + side * 0.011, y, 0.66),
                (0.02, 0.77, 0.45), mats["panel"], 0.008, root)
            for dy in (-0.32, 0.32):
                for z in (0.47, 0.85):
                    bolt("Paladin locker fastener", (x + side * 0.024, y + dy, z),
                         (side, 0, 0), mats, root)
            for dy in (-0.26, 0.26):
                box("Paladin locker hinge", (x + side * 0.03, y + dy, 0.88),
                    (0.033, 0.08, 0.04), mats["metal"], 0.006, root)
        front_panel("Paladin front access hatch", side * 0.64, -2.81, 0.66,
                    0.94, 0.42, mats, root)
        front_handle("Paladin front hatch handle", side * 0.64, -2.84, 0.77,
                     0.17, mats, root)
    box("Paladin turret support deck", (0, -1.80, 0.96), (1.95, 1.38, 0.08),
        mats["panel"], 0.015, root)


def _fixed_gun_exterior(mats, root):
    drum("Paladin fixed pedestal rim", (0, -1.80, 1.0), (0, -1.80, 1.12),
         0.61, mats["dark"], root, 48)
    drum("Paladin fixed pedestal body", (0, -1.80, 1.12), (0, -1.80, 1.24),
         0.57, mats["paint"], root, 48)
    for side in (-1, 1):
        side_shell("Paladin closed faceted side enclosure", [
            (-2.34, 1.18), (-1.18, 1.18), (-1.12, 1.48),
            (-1.32, 1.65), (-2.21, 1.61), (-2.38, 1.43),
        ], side * 0.37, side * 0.91, mats["paint"], root, 0.016)
        side_shell("Paladin fixed outer cheek", [
            (-2.03, 1.24), (-1.30, 1.24), (-1.26, 1.57),
            (-1.70, 1.96), (-1.96, 1.86),
        ], side * 0.28, side * 0.39, mats["panel"], root, 0.015)
        drum("Paladin static cheek cap", (side * 0.39, -1.75, 1.70),
             (side * 0.414, -1.75, 1.70), 0.14, mats["paint"], root, 32)
        for angle in range(0, 360, 60):
            a = math.radians(angle)
            bolt("Paladin cheek cap cosmetic bolt",
                 (side * 0.423, -1.75 + 0.104 * math.cos(a), 1.70 + 0.104 * math.sin(a)),
                 (side, 0, 0), mats, root, 0.008)
    # Closed rear fairing substitutes for exposed feed/mechanical detail.
    box("Paladin sealed rear equipment fairing", (0, -1.20, 1.64),
        (0.50, 0.58, 0.52), mats["dark"], 0.065, root)
    origin, elevation = (0, -1.80, 1.70), math.radians(18)
    angled_cover("Paladin closed tapered upper fairing", origin,
                  [(-0.28, 0.17, 0.16), (0.48, 0.20, 0.19), (0.86, 0.085, 0.08)],
                  elevation, mats["paint"], root)
    drum("Paladin solid barrel exterior", fore_point(origin, 0.82, elevation),
         fore_point(origin, 2.60, elevation), 0.038, mats["dark"], root)
    drum("Paladin closed outer muzzle collar", fore_point(origin, 2.50, elevation),
         fore_point(origin, 2.62, elevation), 0.065, mats["dark"], root, 24)
    drum("Paladin opaque muzzle end", fore_point(origin, 2.62, elevation),
         fore_point(origin, 2.624, elevation), 0.028, mats["seam"], root, 24)


def _cabinet_and_closed_reel(mats, root):
    box("Paladin closed equipment cabinet", (0.38, 1.06, 1.14),
        (1.30, 1.21, 1.58), mats["paint"], 0.022, root)
    front_panel("Paladin cabinet access door", 0.38, 0.445, 1.15, 1.13, 1.38, mats, root)
    front_handle("Paladin cabinet door handle", 0.79, 0.41, 1.16, 0.12, mats, root)
    for side in (-1, 1):
        x = 0.38 + side * 0.657
        for z in (0.67, 0.94, 1.55):
            for j in range(5):
                box("Paladin sealed cabinet ventilation slit", (x, 0.99, z + 0.024 * j),
                    (0.014, 0.43, 0.01), mats["seam"], 0.002, root)
    # A closed reel-shaped cover preserves the photographed round silhouette.
    # No wound cable, connectors, wiring path or working reel is represented.
    drum("Paladin closed reel housing", (-0.96, -0.02, 1.02),
         (-0.52, -0.02, 1.02), 0.56, mats["dark"], root, 48)
    for x in (-0.99, -0.49):
        drum("Paladin closed reel side rim", (x - 0.017, -0.02, 1.02),
             (x + 0.017, -0.02, 1.02), 0.61, mats["panel"], root, 48)
        drum("Paladin closed reel boss", (x - 0.02, -0.02, 1.02),
             (x + 0.025, -0.02, 1.02), 0.09, mats["metal"], root, 24)
    for x in (-1.04, -0.44):
        beam("Paladin reel cover seat", (x, -0.02, 0.35), (x, -0.02, 1.02),
             0.06, 0.08, mats["paint"], root)


def _mast(mats, root):
    x, y = 0.35, 1.90
    drum("Paladin mast ground pedestal", (x, y, 0.35), (x, y, 0.52),
         0.26, mats["panel"], root, 32)
    drum("Paladin closed lower mast", (x, y, 0.52), (x, y, 2.42),
         0.15, mats["paint"], root, 32)
    drum("Paladin closed upper mast", (x, y, 2.38), (x, y, 3.50),
         0.115, mats["paint"], root, 32)
    for z in (1.0, 2.38, 3.27):
        drum("Paladin mast external collar", (x, y, z), (x, y, z + 0.065),
             0.17 if z < 2.5 else 0.135, mats["panel"], root, 32)
    box("Paladin mast closed head block", (x, y, 3.48), (0.55, 0.55, 0.31),
        mats["panel"], 0.025, root)
    # Four opaque chamfered radomes, visually based on the actual MSI photos.
    for index, yaw in enumerate((0, math.pi / 2, math.pi, 3 * math.pi / 2)):
        local = [(-0.38, -0.15), (-0.33, -0.20), (0.33, -0.20), (0.38, -0.15),
                 (0.38, 0.15), (0.33, 0.20), (-0.33, 0.20), (-0.38, 0.15)]
        def ring(depth, scale):
            return [(x + (px * scale) * math.cos(yaw) - depth * math.sin(yaw),
                     y + (px * scale) * math.sin(yaw) + depth * math.cos(yaw),
                     3.55 + pz * scale) for px, pz in local]
        # Short closed supports attach each broad panel without intersecting
        # its neighbours. The pale face is seated 3 mm into its backing.
        support = box(f"Paladin radar {index + 1} fixed rear support",
                      (x + 0.345 * math.sin(yaw), y - 0.345 * math.cos(yaw), 3.48),
                      (0.24, 0.18, 0.18), mats["panel"], 0.008, root)
        support.rotation_euler.z = yaw
        closed_loft(f"Paladin radar {index + 1} closed backing",
                    [ring(-0.395, 1), ring(-0.515, 1)], mats["paint"], root, 0.008)
        closed_loft(f"Paladin radar {index + 1} flat pale radome",
                    [ring(-0.512, 0.93), ring(-0.525, 0.93)], mats["foam"], root, 0.005)
    drum("Paladin mast short top aerial", (x, y, 3.63), (x, y, 4.01),
         0.013, mats["dark"], root, 12)
    box("Paladin aerial cap", (x, y, 4.025), (0.045, 0.045, 0.04),
        mats["dark"], 0.005, root)


def _optics(mats, root):
    x, y = -0.76, 0.81
    drum("Paladin optics fixed pedestal", (x, y, 0.35), (x, y, 1.63),
         0.13, mats["paint"], root, 32)
    drum("Paladin optics pedestal shoulder", (x, y, 1.60), (x, y, 1.76),
         0.18, mats["panel"], root, 32)
    box("Paladin closed optical head", (x, y, 1.96), (0.54, 0.43, 0.42),
        mats["paint"], 0.038, root)
    optical_window("Paladin main optical window", x - 0.12, y - 0.221, 1.99,
                   0.10, mats, root)
    optical_window("Paladin secondary optical window", x + 0.13, y - 0.221, 2.04,
                   0.060, mats, root)
    optical_window("Paladin lower optical window", x + 0.13, y - 0.221, 1.90,
                   0.035, mats, root)
    for dx in (-0.31, 0.31):
        box("Paladin optics fixed yoke cheek", (x + dx, y, 1.88),
            (0.05, 0.27, 0.30), mats["panel"], 0.015, root)
    beam("Paladin optics fixed yoke seat", (x - 0.31, y, 1.75),
         (x + 0.31, y, 1.75), 0.08, 0.09, mats["panel"], root)


def build_paladin(mats, root):
    """Build the photographed flatrack configuration; no wheel motion exists."""
    _flatrack(mats, root)
    _front_storage(mats, root)
    _fixed_gun_exterior(mats, root)
    _cabinet_and_closed_reel(mats, root)
    _mast(mats, root)
    _optics(mats, root)
    return {}

"""Representative pickup carriers for two photographed jammer exteriors.

Neither manufacturer source establishes a Hilux installation. The reused
2016 Hilux is a game carrier; its rack, placement and Jupiter covered aerials
are original visual composition. Equipment is fixed and non-functional.
"""

from apache_primitives import box, cylinder, tube
from hilux_vehicle import build_hilux
from jammer_parts import covered_aerial, jupiter_enclosure, sensofusion_enclosure


def _bed_rack(mats, root, top):
    """Cosmetic closed support, seated inside the existing pickup load bed."""
    floor = .815
    for x in (-.42, .42):
        for y in (1.17, 2.30):
            box("Representative rack seated foot", (x, y, floor + .012),
                (.12, .12, .026), mats["metal"], bevel=.006, parent=root)
            box("Representative rack upright", (x, y, (floor + top) / 2),
                (.034, .034, top - floor), mats["panel"], bevel=.004, parent=root)
            for dx in (-.037, .037):
                cylinder("Rack cosmetic foot fixing", (x + dx, y, floor + .023),
                         (x + dx, y, floor + .030), .006, mats["metal"], parent=root)
        tube("Representative rack diagonal brace", [(x, 1.17, floor + .08),
             (x, 2.30, top - .04)], .010, mats["panel"], root)
    for y in (1.17, 2.30):
        box("Representative rack crossbar", (0, y, top - .022),
            (.88, .042, .042), mats["panel"], bevel=.004, parent=root)
    box("Representative closed equipment tray", (0, 1.735, top),
        (1.02, 1.24, .030), mats["panel"], bevel=.008, parent=root)
    for side in (-1, 1):
        box("Equipment tray shallow edge", (side * .502, 1.735, top + .026),
            (.016, 1.24, .046), mats["panel"], bevel=.004, parent=root)


def build_jammer_jupiter(mats, root):
    """Reuse the frozen carrier and return its four unchanged wheel pivots."""
    wheels = build_hilux(mats, root)
    _bed_rack(mats, root, 1.48)
    jupiter_enclosure((0, 1.92), 1.515, mats, root)
    # The published product photo shows the enclosure, not this carrier array.
    for index, (x, y, height) in enumerate([
            (-.36, 1.25, 1.035), (.36, 1.25, .905),
            (-.36, 2.22, .705), (.36, 2.22, .805)]):
        covered_aerial(f"Representative Jupiter cover {index + 1}",
                       (x, y), 1.515, height, .018, mats, root)
        box("Jupiter cover cosmetic plinth", (x, y, 1.508),
            (.075, .075, .026), mats["dark"], bevel=.007, parent=root)
    root["carrier_configuration"] = "Representative Hilux, no verified manufacturer installation"
    root["equipment_configuration"] = "Reference-led Jupiter shell; illustrative rack and aerial covers"
    return wheels


def build_jammer_sf(mats, root):
    """Portable-unit exterior at an explicitly approximate artistic scale."""
    wheels = build_hilux(mats, root)
    _bed_rack(mats, root, 1.28)
    for x in (-.22, .22):
        box("Sensofusion cosmetic support shoe", (x, 1.93, 1.305),
            (.09, .24, .026), mats["dark"], bevel=.006, parent=root)
    sensofusion_enclosure((0, 1.93), 1.318, mats, root)
    root["carrier_configuration"] = "Representative Hilux, no verified manufacturer installation"
    root["equipment_configuration"] = "Photo-proportioned Sensofusion portable exterior; scale estimated"
    return wheels

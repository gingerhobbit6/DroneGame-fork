"""Photograph-led exterior studies of five compact radar products."""

import math

from apache_primitives import box, cylinder, label, tube
from equipment_radio_parts import bolts, flange_bolts, group, handle, lathe, local_material, stand


def build_iris(m, root):
    head, _ = stand(m, root)
    # The visible cover stays still. The rotating antenna is enclosed, not modelled.
    lathe("IRIS closed weather radome", [(.025, .25), (.047, .271), (.10, .271),
          (.49, .254), (.56, .242), (.606, .215), (.629, .15), (.63, .015)], m["paint"], head)
    cylinder("Radome retention band", (0, 0, .031), (0, 0, .052), .275, m["metal"], 64, parent=head)
    cylinder("Lower radome gasket", (0, 0, .021), (0, 0, .03), .259, m["rubber"], 64, parent=head)
    flange_bolts(head, m, .245, .008, 8)
    label("Housing identification", "IRIS", (0, -.271, .16), .048, m["foam"], (math.pi / 2, 0, 0), parent=head)
    return {}


def build_echoguard(m, root):
    head, _ = stand(m, root)
    panel = group("equipment_panel", head)
    # Manufacturer dimension drawing: width 203, height 163, depth 57 mm.
    box("EchoGuard back casting", (0, .006, .1065), (.203, .033, .163), m["paint"], .005, parent=panel)
    box("Front electronics gasket", (0, -.017, .086), (.193, .010, .119), m["rubber"], .004, parent=panel)
    box("Front RF window", (0, -.028, .087), (.191, .022, .118), m["paint"], .005, parent=panel)
    box("Moulded horizontal window rib", (0, -.041, .086), (.173, .003, .002), m["panel"], .001, parent=panel)
    # Dark slots and raised rear fins reproduce the visible cooling silhouette.
    for x in [-.092 + i * .008 for i in range(24)]:
        if abs(x) < .012 or .052 < abs(x) < .065:
            continue
        box("Upper ventilation slot", (x, -.012, .171), (.004, .003, .027), m["dark"], .0018, parent=panel)
        box("Rear cooling fin", (x, .026, .103), (.0018, .014, .15), m["panel"], 0, parent=panel)
    bolts(panel, m, .176, .10, -.04, .085, .002)
    cylinder("Rear cable socket", (.025, .028, .049), (.025, .039, .049), .007, m["metal"], parent=panel)
    tube("Short service lead", [(.025, .04, .049), (.025, .07, .035), (0, .065, .007)], .003, m["rubber"], parent=panel)
    return {}


def build_a800(m, root):
    head, _ = stand(m, root, radius=.49)
    panel = group("equipment_panel", head)
    glass_fibre = local_material("A800 pale RF windows", (.49, .55, .59), .67)
    box("A800 folded enclosure", (0, 0, .305), (.60, .235, .55), m["paint"], .028, parent=panel)
    box("Rear mounting plate", (0, .12, .305), (.59, .018, .55), m["dark"], .008, parent=panel)
    for z in (.125, .305, .485):
        box("Window dark perimeter", (0, -.124, z), (.52, .012, .132), m["seam"], .012, parent=panel)
        box("Triple RF window", (0, -.132, z), (.505, .008, .117), glass_fibre, .009, parent=panel)
        bolts(panel, m, .475, .091, -.138, z, .004)
        for x in (-.15, 0, .15):
            for dz in (-.047, .047):
                cylinder("Window edge screw", (x, -.138, z + dz), (x, -.141, z + dz), .003, m["metal"], 8, parent=panel)
    for x in (-.292, .292):
        handle(panel, m, x, .025, .18, .25)
    for x in (-.22, .22):
        box("Bottom installation foot", (x, .025, .016), (.10, .24, .028), m["dark"], .006, parent=panel)
        cylinder("Downward capped socket", (x, .075, .02), (x, .075, -.005), .012, m["metal"], parent=panel)
    box("Lower mounting crossplate", (0, .025, .02), (.52, .18, .03), m["dark"], .004, parent=panel)
    return {}


def build_a400(m, root):
    head, _ = stand(m, root, radius=.49)
    panel = group("equipment_panel", head)
    window = local_material("A400 pale antenna windows", (.60, .66, .68), .64)
    # A402 single sector; the game can arrange copies into multi-sector installations.
    box("A402 main enclosure", (0, .025, .285), (.666, .128, .503), m["paint"], .012, parent=panel)
    for z in (.085, .485):
        box("W20S antenna housing", (0, -.066, z), (.67, .080, .14), m["paint"], .007, parent=panel)
        box("W20S RF window border", (0, -.111, z), (.652, .012, .124), m["metal"], .009, parent=panel)
        box("W20S RF window", (0, -.12, z), (.63, .008, .105), window, .008, parent=panel)
        bolts(panel, m, .61, .092, -.126, z, .0035)
        for x in (-.21, -.07, .07, .21):
            for dz in (-.05, .05):
                cylinder("Antenna cover screw", (x, -.125, z + dz), (x, -.128, z + dz), .003, m["metal"], 8, parent=panel)
    for x in (-.3, .3):
        handle(panel, m, x, .09, .21, .17)
        box("Rear reinforcement rail", (x, .10, .285), (.035, .035, .45), m["panel"], .004, parent=panel)
    for x in (-.13, .13):
        cylinder("Rear circular connector", (x, .09, .22), (x, .13, .22), .018, m["metal"], parent=panel)
    tube("External service loop", [(-.13, .14, .22), (-.16, .19, .06), (.16, .19, .06), (.13, .14, .22)], .009, m["rubber"], parent=panel)
    return {}


def build_spexer(m, root):
    head, _ = stand(m, root, radius=.49)
    panel = group("equipment_panel", head)
    cylinder("Antenna pedestal adapter", (0, 0, .025), (0, 0, .081), .039, m["metal"], parent=panel)
    # Size per antenna is published; bolt spacing and casting relief are visual approximations.
    box("SPEXER antenna housing", (0, 0, .33), (.60, .115, .50), m["paint"], .007, parent=panel)
    box("Smooth closed antenna face", (0, -.061, .33), (.58, .012, .48), m["panel"], .004, parent=panel)
    bolts(panel, m, .57, .47, -.07, .33, .0035)
    for x in [-.27 + i * .03 for i in range(19)]:
        box("Rear cooling fin", (x, .078, .33), (.007, .038, .45), m["paint"], 0, parent=panel)
    for z in (.13, .23, .33, .43, .53):
        box("Rear cross brace", (0, .099, z), (.57, .013, .012), m["panel"], .002, parent=panel)
    for x in (-.286, .286):
        box("Side mounting rail", (x, .06, .33), (.022, .065, .50), m["paint"], .003, parent=panel)
        handle(panel, m, x, .089, .24, .15)
    for x in (-.15, -.09, .12):
        cylinder("Sealed rear socket", (x, .095, .12), (x, .12, .12), .012, m["metal"], parent=panel)
    return {}

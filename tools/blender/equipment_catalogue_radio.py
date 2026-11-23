"""Catalogue and colour choices for publicly photographed radar and RF housings."""


def equipment(name, builder, configuration, references, panel_width=None):
    rig = {"head": "equipment_head", "support": "equipment_mount", "mountHeight": 1.2, "mode": "mast"}
    if panel_width is not None:
        rig["panels"] = {"node": "equipment_panel", "width": panel_width}
    return {"name": name, "build": builder, "motions": {}, "category": "equipment",
            "grounded": True, "render_directory": "equipment-radio", "equipment": rig,
            "configuration": configuration + " Representative 1.2 m inspection tripod; gameplay mast height is independent.",
            "references": references}


RADIO_ASSETS = {
    "radar": equipment(
        "Robin Radar IRIS", "equipment_radars:build_iris",
        "Current olive enclosed radome exterior, 550 mm diameter and 630 mm height. The outer housing does not rotate.",
        ["https://www.robinradar.com/products/iris-radar",
         "https://www.robinradar.com/hubfs/New%20Website%202024/Resources/Datasheet/IRIS%20Productsheet_070624.pdf"]),
    "radar_s": equipment(
        "Echodyne EchoGuard", "equipment_radars:build_echoguard",
        "Single sector panel, tan housing with a front window and ventilated rear casting. Published envelope 203 x 163 x 57 mm.",
        ["https://www.echodyne.com/radar-systems/echoguard",
         "https://cdn.prod.website-files.com/6a847bd932b6b758ce189d29/6a847bd932b6b758ce18aca1_TS-EchoGuard-Echodyne_6JL.pdf"], .203),
    "radar_a800": equipment(
        "Blighter A800 Mk 2", "equipment_radars:build_a800",
        "Single Mk 2 panel with three pale antenna windows, deep tan casing and black side handles. Nominal casing 600 x 550 x 270 mm; small details approximate.",
        ["https://blighter.com/products/a800-mk-2-multi-mode-radar/",
         "https://blighter.com/wp-content/uploads/2025/10/blighter-a800-mk-2-4d-multi-mode-radar-datasheet-bss-4003-MR.pdf"], .608),
    "radar_l": equipment(
        "HENSOLDT SPEXER 2000 3D MkIII", "equipment_radars:build_spexer",
        "One olive antenna unit with closed front, rear cooling fins, side rails and sealed connectors. Published per-antenna envelope 0.6 x 0.5 x 0.16 m; installation hardware approximate.",
        ["https://www.hensoldt.net/products/spexer-2000-3d-mkiii-land-ground-based-air-defence",
         "https://dam.hensoldt.net/m/5852392628b8158c/original/Spexer-2000-3D-MkIII-Radar-GBAD-EN.pdf"], .60),
    "radar_a400": equipment(
        "Blighter A400 series / A402", "equipment_radars:build_a400",
        "One A402 sector unit with upper and lower W20S antenna windows. Published 666 x 503 x 128 mm body excludes protruding antennas; complete exterior dimensions are approximate.",
        ["https://blighter.com/products/a400-series-radars/",
         "https://blighter.com/wp-content/uploads/2025/10/blighter-a400-series-radars-datasheet-bss-1311.pdf"], .67),
    "rf": equipment(
        "Dedrone RF-360", "equipment_rf:build_dedrone",
        "White tapered cylindrical radome with blue band and rounded underside. Published housing 300 mm diameter and 405 mm height, excluding mounting collar.",
        ["https://www.dedrone.com/sensors/rf-360",
         "https://l.dedrone.com/hubfs/Downloads%20-%20PDFs/DS_RF360-360T_en_web.pdf"]),
    "rf_s": equipment(
        "MyDefence Wingman 103", "equipment_rf:build_wingman",
        "Ribbed receiver with attached lower battery, side protection and top controls, using the 244 x 96 x 54 mm body envelope. Tripod adapter is illustrative; the actual product is wearable.",
        ["https://mydefence.com/wearable-solutions/wingman-drone-detector/",
         "https://mydefence.com/wp-content/uploads/2026/02/MyDefence_Flyer_Wingman_103-105_Q1-2026.pdf"]),
    "rf_elysion": equipment(
        "Elysion RF DF, comparable ADD557SR exterior", "equipment_rf:build_elysion",
        "Elysion names a configurable system family, not a verified sensor enclosure. This uses the visually documented R&S ADD557SR shallow radome and central whip as an explicitly comparable RF direction-finding product. No claim of a particular HENSOLDT installation.",
        ["https://www.hensoldt.net/products/elysion-c-uas-shelterised-asset-protection",
         "https://cdn.rohde-schwarz.com.cn/pws/dl_downloads/pdm/cl_brochures_and_datasheets/product_brochure/3608_8534_12/ADD557SR_bro_en_3608-8534-12_v0400.pdf"]),
    "rf_l": equipment(
        "Aaronia AARTOS / IsoLOG 3D DF", "equipment_rf:build_aartos",
        "White 960 mm closed dome with flange fasteners and shallow underside, based on the IsoLOG 3D DF product sheet. Internal antenna elements are intentionally hidden by the real weather cover.",
        ["https://aaronia.com/en/produkte/antennas",
         "https://downloads.aaronia.com/datasheets/antennas/IsoLOG/Aaronia_IsoLOG_3D_Antenna_Array.pdf"]),
    "rf_airfence": equipment(
        "Sensofusion Airfence 7", "equipment_rf:build_airfence",
        "Black 240 x 65 x 410 mm receiver with cooling fins, plus the photographed covert white cuboid antenna. Antenna size and compact bracket arrangement are illustrative, not a surveyed factory installation.",
        ["https://sensofusion.com/airfence/",
         "https://sensofusion.com/wp-content/uploads/sf-senso-unit-full-1600x719.jpg",
         "https://sensofusion.com/wp-content/uploads/af-cube.png"]),
}


RADIO_PALETTES = {
    "radar": ((.12, .15, .085), .58, 2601),
    "radar_s": ((.47, .39, .28), .66, 2602),
    "radar_a800": ((.48, .36, .19), .66, 2603),
    "radar_l": ((.22, .27, .18), .69, 2604),
    "radar_a400": ((.52, .36, .16), .65, 2605),
    "rf": ((.78, .80, .79), .48, 2606),
    "rf_s": ((.075, .079, .070), .72, 2607),
    "rf_elysion": ((.74, .72, .65), .57, 2608),
    "rf_l": ((.75, .77, .76), .56, 2609),
    "rf_airfence": ((.033, .039, .047), .49, 2610),
}

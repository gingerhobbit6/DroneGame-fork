"""References and authoring contracts for the final effector and class visuals."""

QUAD = {name: "Y" for name in ("rotor_fl", "rotor_fr", "rotor_rl", "rotor_rr")}
STING = "https://wildhornets.com/en/sting-interceptor"
P1 = "https://mvs.gov.ua/news/rozraxunki-bezpilotnikiv-perexopliuvaciv-pidrozdilu-straz-poliuiut-na-vorozi-povitriani-cili-na-limanskomu-napriamku"
FRANKENBURG = "https://frankenburg.tech/missile-systems/"
DRAGONFIRE = "https://www.gov.uk/government/news/advanced-future-military-laser-achieves-uk-first"
IRON_BEAM = "https://www.rafael.co.il/wp-content/uploads/2024/03/iron-beam-39880236.pdf"


def ground(name, build, height, emitter, kind, configuration, references):
    return {
        "name": name, "build": build, "motions": {}, "grounded": True,
        "category": "equipment", "render_directory": "remaining-assets",
        "configuration": configuration, "references": references,
        "equipment": {"head": "equipment_head", "support": "equipment_mount",
                      "mountHeight": height, "mode": "fixed"},
        "articulation": {"head": "equipment_head", "spin": None, "yawOffset": 0,
                         "emitter": {"node": "equipment_head", "position": emitter, "kind": kind}},
    }


def aircraft(name, build, motions, configuration, references):
    return {"name": name, "build": build, "motions": motions,
            "category": "aircraft", "render_directory": "remaining-assets",
            "configuration": configuration, "references": references}


REMAINING_ASSETS = {
    "interceptor": ground(
        "STING parked deployment equipment", "equipment_interceptors:build_interceptor", .32,
        [0, .66, 0], "launch",
        "Manufacturer-photographed upright STING exterior on representative closed transit cases. Cases and dimensions are art estimates; no dedicated launcher is asserted.", [STING]),
    "interceptor_p1": ground(
        "P1-SUN parked deployment equipment", "equipment_interceptors:build_interceptor_p1", .32,
        [0, .79, 0], "launch",
        "P1-SUN exterior with pale panels informed by the July 2026 Border Guard photograph, parked upright on representative closed transit cases. No exact launch equipment or surveyed dimensions are claimed.", [P1]),
    "missile_s": ground(
        "Frankenburg Mark I representative launcher", "equipment_interceptors:build_missile_s", 1.18,
        [-.105, .622, .266], "launch",
        "Closed four-canister display reflecting the maker's stated standard quantity. Tripod, cradle, elevation and dimensions are illustrative; public test-stand photographs do not verify this production layout.",
        [FRANKENBURG, "https://frankenburg.tech/media-assets/"]),
    "laser": ground(
        "UK DragonFire demonstrator", "equipment_lasers:build_laser", 1.18,
        [-.48, .65, .489], "beam",
        "January 2024 MOD white asymmetric twin-aperture demonstrator exterior. Amber main window, smaller green window and upper camera. Closed cabinet/pallet and scale are representative; not the later naval installation.",
        [DRAGONFIRE, "https://assets.publishing.service.gov.uk/media/65a52de5867cd800135ae875/s960_dragon_fire.jpg"]),
    "laser_l": ground(
        "Rafael Iron Beam director", "equipment_lasers:build_laser_l", 1.3,
        [.10, .69, .519], "beam",
        "Rafael brochure tan beam-director exterior: large blue-green aperture, smaller upper optic, raised hood and side yoke. Closed base cabinet and overall dimensions are representative; no power or cooling equipment internals.",
        [IRON_BEAM, "https://www.rafael.co.il/system/iron-beam/"]),
    "spotter": aircraft(
        "Generic fixed-wing spotter", "generic_airframes:build_spotter", {"propeller": "Z"},
        "Unmarked Orlan-like reconnaissance class representative with 3.0 m nominal span. Original researched geometry uniformly scaled to the game's generic class, not an additional manufacturer-specific drone.",
        ["https://war-sanctions.gur.gov.ua/en/uav/207/", "https://commons.wikimedia.org/wiki/File:Orlan-10_(1).jpg"]),
    "fo": aircraft(
        "Generic fibre-optic quadcopter", "generic_airframes:build_fo", QUAD,
        "Unmarked rectangular-frame fibre-optic class representative using the original KVN exterior family. Uniformly fitted to the game's 0.35 m class span, not a claim that the real KVN is this small. Closed capsule only; no cable deployment.",
        ["https://war-sanctions.gur.gov.ua/en/uav/486"]),
    "fpv": aircraft(
        "Generic FPV quadcopter", "generic_airframes:build_fpv", QUAD,
        "Unmarked carbon-frame FPV class representative, derived from the original hobby quad artwork and fitted to the game's 0.35 m nominal span. No payload or electronics; not a precise Chimera7 replica.",
        ["https://iflight-rc.eu/en/products/chimera7-pro-v2-o4-gps",
         "https://iflight-rc.eu/cdn/shop/files/chimera7-pro-v2-o4-gps-203582.png?v=1744331696&width=1000"]),
    "fw": aircraft(
        "Generic fixed-wing strike drone", "generic_airframes:build_fw", {"propeller": "Z"},
        "Unmarked piston-powered delta-wing class representative based on the original Shahed-family exterior study, uniformly fitted to a 2.5 m nominal span. No additional named production variant is claimed.",
        ["https://commons.wikimedia.org/wiki/File:2023_IRGC_Aerospace_Force_achievements_Exhibition_in_Qom_(33).jpg",
         "https://www.dia.mil/Portals/110/Documents/News/Military_Power_Publications/UAV_Book.pdf"]),
}

REMAINING_PALETTES = {
    "interceptor": ((.026, .033, .027), .63, 28104),
    "interceptor_p1": ((.028, .032, .032), .62, 28105),
    "missile_s": ((.13, .17, .10), .68, 28106),
    "laser": ((.70, .73, .70), .55, 28107),
    "laser_l": ((.48, .39, .27), .64, 28108),
    "spotter": ((.48, .51, .48), .64, 28109),
    "fo": ((.16, .19, .13), .68, 28110),
    "fpv": ((.21, .23, .22), .61, 28111),
    "fw": ((.51, .52, .46), .66, 28112),
}

"""Fixed researched catalogue for the ten missing jammer exteriors."""

DS = 'https://www.droneshield.com/products-dismounted'
MK3 = 'https://announcements.asx.com.au/asxpdf/20190715/pdf/446lzqk0qszn9n.pdf'
FIXED = 'https://announcements.asx.com.au/asxpdf/20170703/pdf/43kc9x2rqfdl7z.pdf'
AUDS = 'https://www.vision4ce.net/34_product-details-AUDS.html'
NEO = 'https://www.kirintec.com/wp-content/uploads/2022/12/Kirintec-K-CEMA-NEO-A4-0722-WEB.pdf'
SKYWIPER = 'https://ntservice.eu/wp-content/uploads/2025/10/Techninical_specification_EDM4S_v9_EN.pdf'
SKYWIPER_PHOTO = 'https://www.targikielce.pl/storage/file/core_files/2026/8/28/62d0ef8ee3919c3b56f79541c137daa1/SkyWiper-EDM4S-26.v1.pdf'
KVERTUS = 'https://naudi.com.ua/products/kvertus-ad-g-6'


def entry(name, builder, mount, configuration, references, emitter, mode='mast'):
    return {
        'name': name, 'build': builder, 'motions': {}, 'category': 'equipment',
        'grounded': True, 'render_directory': 'equipment-jamming',
        'configuration': configuration, 'references': references,
        'equipment': {'head': 'equipment_head', 'support': 'equipment_mount',
                      'mountHeight': mount, 'mode': mode},
        'articulation': {'head': 'equipment_head', 'spin': None, 'yawOffset': 0,
                         'emitter': {'node': 'equipment_head', 'position': emitter, 'kind': 'beam'}},
    }


JAMMING_ASSETS = {
    'jammer': entry('Generic portable tripod jammer', 'equipment_jammers:build_jammer', 1.5,
        'Illustrative two-cover portable jammer on an original tripod; weatherproof cover styling follows public DroneCannon imagery, not an identified product.',
        [FIXED], [0, .32, .11]),
    'jammer_s': entry('Generic compact tripod jammer', 'equipment_jammers:build_jammer_s', 1.3,
        'Illustrative single-cover compact jammer on an original tripod; a visual analogue of public fixed-site antenna enclosures, not a named product.',
        [FIXED], [0, .20, .11]),
    'jammer_l': entry('Generic fixed-site jammer array', 'equipment_jammers:build_jammer_l', 1.7,
        'Four-sided mast array inspired by the original DroneCannon installation photograph. Compact display stand and enclosure spacing are illustrative.',
        [FIXED], [0, .4, .46]),
    'jammer_auds': entry('AUDS RF inhibitor exterior', 'equipment_jammers:build_jammer_auds', 1.6,
        'Early AUDS partner photograph with three unequal long cylindrical antenna covers and adjacent optical housing. Approximate scale; radar and full system installation omitted.',
        [AUDS, 'https://www.vision4ce.net/images/products/AUDS_Anti_UAV.png'], [.29, .63, .708]),
    'jammer_neo': entry('K-CEMA NEO with illustrative operator', 'equipment_handheld:build_jammer_neo', 1.5,
        'Published-size NEO chassis, twin lower batteries and three different antenna covers on an illustrative open-back harness and original soldier. Harness fit and antenna lengths are approximations.',
        [NEO], [0, .35, -.24], 'operator'),
    'jammer_mk4': entry('DroneGun Mk4 with illustrative operator', 'equipment_handheld:build_jammer_mk4', 1.5,
        'Matte-black Mk4 pistol exterior with broad front cover, side cooling ribs and rear battery. Approximate dimensions; original static soldier pose.',
        [DS, 'https://images.squarespace-cdn.com/content/v1/660a32624c94dd36e509baf3/d3882ca1-9e57-4334-b092-b0dec5848f8a/DroneGun%2BMk4.png'],
        [0, -.049, .732], 'operator'),
    'jammer_skywiper': entry('EDM4S SkyWiper with illustrative operator', 'equipment_handheld:build_jammer_skywiper', 1.5,
        'Rifle-imitation frame, flared rectangular cover, separate cylindrical lower cover, sight and battery, following photographs in the maker-uploaded 2026 MSPO brochure. Antenna fits vary; dimensions and static operator pose are approximate.',
        [SKYWIPER_PHOTO, SKYWIPER],
        [.19, -.17, 1.112], 'operator'),
    'jammer_kvertus': entry('Kvertus AD G-6+ with illustrative operator', 'equipment_handheld:build_jammer_kvertus', 1.5,
        'NAUDI manufacturer-supplied photograph: broad moulded case, diagonal front ribs, top carry handle, rear grip, external fan grille and lower battery. Approximate dimensions.',
        [KVERTUS, 'https://naudi.com.ua/cdn/shop/files/2024-07-10_11.23.00PM.png?v=1720643018&width=1946'],
        [.10, -.03, 1.03], 'operator'),
    'jammer_dgmk3': entry('DroneGun MkIII with illustrative operator', 'equipment_handheld:build_jammer_dgmk3', 1.5,
        'Original 2019 MkIII exterior, fitted approximately to the published 470 x 116 x 216 mm envelope, with smooth front enclosure and separate rear battery. Original static soldier pose.',
        [MK3], [0, -.067, .598], 'operator'),
    'jammer_dgtac': entry('DroneGun Tactical with illustrative operator', 'equipment_handheld:build_jammer_dgtac', 1.5,
        'Manufacturer photograph with open rectangular front frame, triangular lower antenna cover, cylindrical upper cover, finned casing, sight and shoulder stock. Approximate dimensions.',
        [DS, 'https://images.squarespace-cdn.com/content/v1/660a32624c94dd36e509baf3/3e83ff94-2c1f-47db-bc81-78d700cad3e4/DroneGun%2BTactical.png'],
        [.19, -.015, 1.19], 'operator'),
}

JAMMING_PALETTES = {
    'jammer': ((.35, .37, .34), .64, 2701),
    'jammer_s': ((.34, .37, .33), .64, 2702),
    'jammer_l': ((.68, .69, .62), .65, 2703),
    'jammer_auds': ((.47, .38, .22), .65, 2704),
    'jammer_neo': ((.13, .17, .095), .67, 2705),
    'jammer_mk4': ((.035, .039, .041), .63, 2706),
    'jammer_skywiper': ((.035, .039, .042), .65, 2707),
    'jammer_kvertus': ((.045, .046, .048), .64, 2708),
    'jammer_dgmk3': ((.041, .046, .051), .63, 2709),
    'jammer_dgtac': ((.042, .047, .051), .63, 2710),
}

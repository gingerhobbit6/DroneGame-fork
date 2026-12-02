"""Additional carrier exteriors, separate from gameplay mounting rules."""

from drone_catalogue_expansion import vehicle

FOUR_WHEELS = ("wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr")

CARRIER_ASSETS = {
    "boxer": vehicle(
        "Boxer", "boxer_vehicle:build_boxer",
        tuple(f"wheel_{axle}{side}" for axle in range(1, 5) for side in ("l", "r")),
        "Unarmed Boxer 8x8 APC-style carrier; illustrative closed hatch arrangement, optional roof equipment omitted.",
        ["https://www.artec-boxer.com/vehicles/armoured-personnel-carrier/",
         "https://www.artec-boxer.com/fileadmin/user_upload/product-brochures/Update/Artec-BOXER-Armoured-Personnel-Carrier-brochure.pdf",
         "https://www.rheinmetall.com/en/media/news-watch/news/2025/01/2025-01-21-first-boxer-built-in-the-uk-presented"]),
    "mansv": vehicle(
        "MAN SV 6-tonne", "mansv_vehicle:build_mansv", FOUR_WHEELS,
        "MAN SV 6-tonne HX60 4x4, empty fixed dropside cargo bed and removed canopy; approximate exterior.",
        ["https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/1025315/MAN_SV_6T_FS.pdf",
         "https://www.army.mod.uk/media/25687/information-pack-may_2024.pdf",
         "https://www.govsales.uk/index.php/man-hx60-18-330-4x4-drop-side-cargo-truck-50312"]),
    "landrover": vehicle(
        "Land Rover Wolf", "landrover_vehicle:build_landrover", FOUR_WHEELS,
        "Photographed ex-MoD Wolf 110 single-cab bikini pickup conversion, short canvas cab roof and empty bed.",
        ["https://www.mod-sales.com/stock/land-rover-tum-wolf-110-single-cab-bikini-pickup-rhd-1",
         "https://www.landrover.co.uk/content/dam/lrdx/pdfs/uk/brochures/defender/Defender_main_brochure_tcm295-140413.pdf"]),
    "jackal": vehicle(
        "Jackal 2", "jackal_vehicle:build_jackal", FOUR_WHEELS,
        "Unarmed interpretation of photographed tan Supacat Jackal 2 surfaces, open cabin and raised roll cage; approximate fittings.",
        ["https://www.army.mod.uk/learn-and-explore/equipment/reconnaissance-vehicles/jackal-2/",
         "https://supacat.com/media/news/2009/06/supacat-and-babcock-join-forces-to-deliver-74-million-mod-contract/",
         "https://commons.wikimedia.org/wiki/File:Jackal_Vehicle_Returning_from_Afghanistan_MOD_45157200.jpg"]),
    "foxhound": vehicle(
        "Foxhound", "foxhound_vehicle:build_foxhound", FOUR_WHEELS,
        "Desert-tan protected patrol vehicle with closed hatches and no roof weapon.",
        ["https://www.army.mod.uk/learn-and-explore/equipment/protected-patrol-vehicles/foxhound/",
         "https://www.gov.uk/government/news/more-foxhound-vehicles-for-british-army",
         "https://uk.gdls.com/foxhound/"]),
    "van": vehicle(
        "Ford Transit", "transit_vehicle:build_transit", FOUR_WHEELS,
        "White European V363 L3H3 panel van, closed doors and no added surveillance equipment.",
        ["https://www.ford.co.uk/vans-and-pickups/transit",
         "https://www.ford.pt/content/dam/guxeu/pt/pt_pt/documents/feature-pdfs/FT-Transit_Van.pdf"]),
    "lorry": vehicle(
        "DAF LF box lorry", "daf_lf_vehicle:build_daf_lf", FOUR_WHEELS,
        "White 2017 DAF LF 4x2 day cab with a representative 18-tonne box body, wheelbase and rear furniture.",
        ["https://www.daf.com/en/news%20and%20media/news%20articles/global/2017/q3/29%2008%202017%20the%20new%20daf%20lf%20pure%20excellence/",
         "https://www.chesterdaftrucks.co.uk/content/files/daf_lf_brochure_my2017_uk.pdf"]),
}

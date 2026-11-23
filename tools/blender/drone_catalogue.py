from drone_catalogue_projectiles import PROJECTILE_ASSETS
"""Authoring catalogue, with explicit configurations and exported motion axes.

Dimensions are artwork framing hints. They are not manufacturing specifications.
"""

from geran_airframes import build_geran2, build_geran3
from gerbera_airframe import build_gerbera
from kvn_airframe import build_kvn
from lancet_airframe import build_lancet
from molniya_airframe import build_molniya
from orlan_airframe import build_orlan
from shahed_airframe import build_shahed
from drone_catalogue_asia import ASIA_ASSETS
from drone_catalogue_expansion import EXPANSION_ASSETS
from drone_catalogue_mounted import MOUNTED_ASSETS
from drone_catalogue_carriers import CARRIER_ASSETS
from drone_catalogue_crewed import CREWED_ASSETS
from equipment_catalogue_remaining import REMAINING_ASSETS
from equipment_catalogue_observation import OBSERVATION_ASSETS
from equipment_catalogue_radio import RADIO_ASSETS
from equipment_catalogue_jamming import JAMMING_ASSETS


ASSETS = {
    "orlan10": {
        "name": "Orlan-10", "build": build_orlan, "motions": {"propeller": "Z"},
        "configuration": "Photographed conventional-tail reconnaissance airframe; approximate exterior.",
        "references": [
            "https://war-sanctions.gur.gov.ua/en/uav/207/",
            "https://commons.wikimedia.org/wiki/File:Orlan-10_(1).jpg",
            "https://commons.wikimedia.org/wiki/File:Orlan-10_on_the_launch_catapult.jpg",
            "https://commons.wikimedia.org/wiki/File:Orlan-10_UAV_Army-2022_2022-08-20_2287.jpg",
            "https://commons.wikimedia.org/wiki/File:Orlan-10_UAV_Army-2022_2022-08-20_2288.jpg",
            "https://www.joint-forces.com/defence-equipment-news/33546-orlan-10-uav-systems-for-kyrgyzstan",
        ],
    },
    "shahed136": {
        "name": "Shahed-136", "build": build_shahed, "motions": {"propeller": "Z"},
        "configuration": "Piston-propeller baseline shown in 2023 Iranian exhibition photographs.",
        "references": [
            "https://www.dia.mil/Portals/110/Documents/News/Military_Power_Publications/UAV_Book.pdf",
            "https://commons.wikimedia.org/wiki/File:2023_IRGC_Aerospace_Force_achievements_Exhibition_in_Qom_(33).jpg",
            "https://commons.wikimedia.org/wiki/File:2023_IRGC_Aerospace_Force_achievements_Exhibition_in_Kermanshah_(018).jpg",
            "https://www.gichd.org/fileadmin/user_upload/Explosive_Ordnance_Guide_for_Ukraine__GICHD_-_Third_edition__v06_WEB.pdf",
            "https://www.arabnews.com/middle-east/drone-havoc-in-ukraine-puts-irans-asymmetric-warfare-advantage-into-sharp-relief-2236621",
        ],
    },
    "geran2": {
        "name": "Geran-2", "build": build_geran2, "motions": {"propeller": "Z"},
        "configuration": "Dark piston-propeller Russian airframe; approximate photographed exterior.",
        "references": [
            "https://commons.wikimedia.org/wiki/File:Geran-2_drone_in_the_South_of_Moldova,_13_February_2025.jpg",
            "https://tvpworld.com/91926591/pentagon-weighs-ukrainian-drone-interceptors-to-counter-iranian-uavs",
            "https://unn.ua/en/news/russia-is-modernizing-geran-2-drones-using-foreign-components-over-100-of-which-have-been-identified-hur",
        ],
    },
    "geran3": {
        "name": "Geran-3", "build": build_geran3, "motions": {},
        "configuration": "Jet-powered delta airframe, with no exposed propeller; approximate exterior.",
        "references": [
            "https://war-sanctions.gur.gov.ua/en/page-geran3",
            "https://www.armyrecognition.com/archives/archives-aerospace-defense/defense-news-aerospace-2025/intelligence-ukraines-capture-of-geran-3-drone-exposes-western-tech-components-inside-russian-weapon",
            "https://commons.wikimedia.org/wiki/File:August_2024_National_Aerospace_Park_tour_for_journalists_(20).jpg",
        ],
    },
    "lancet3": {
        "name": "Lancet-3", "build": build_lancet, "motions": {"propeller": "Z"},
        "configuration": "Original 2019 equal-area double-X-wing Lancet-3, not the later Izdeliye-51 layout.",
        "references": [
            "https://zala-aero.com/news/kalashnikov-predstavil-vysokotochnyj-udarnyj-bespilotnyj-kompleks-zala-lancet/",
            "https://www.gichd.org/fileadmin/user_upload/Explosive_Ordnance_Guide_for_Ukraine__GICHD_-_Third_edition__v06_WEB.pdf",
        ],
    },
    "molniya2": {
        "name": "Molniya-2", "build": build_molniya,
        "motions": {"propeller_left": "Z", "propeller_right": "Z"},
        "configuration": "Grey and white 2025 two-tractor-propeller airframe with conventional tail.",
        "references": [
            "https://commons.wikimedia.org/wiki/File:Molniya-2.png",
            "https://commons.wikimedia.org/wiki/File:Atlant-Aero-Molnija_(wreckage)_%D0%BC%D0%BE%D0%BB%D0%BD%D0%B8%D1%8F_20260702_02cr.jpg",
        ],
    },
    "kvn": {
        "name": "KVN", "build": build_kvn,
        "motions": {name: "Y" for name in ("rotor_fl", "rotor_fr", "rotor_rl", "rotor_rr")},
        "configuration": "Photographed Knyaz Vandal Novgorodsky quad exterior with closed cosmetic canister.",
        "references": [
            "https://war-sanctions.gur.gov.ua/en/uav/486",
            "https://united24media.com/war-in-ukraine/can-fiber-optic-drones-be-stopped-how-ukraine-faces-the-unjammable-threat-12502",
            "https://novvedomosti.ru/articles/subject/57052/",
        ],
    },
    "gerbera": {
        "name": "Gerbera", "build": build_gerbera, "motions": {"propeller": "Z"},
        "configuration": "White 2024 foam airframe, taped edges and single centre fin; approximate scale.",
        "references": [
            "https://war-sanctions.gur.gov.ua/en/uav/329",
            "https://gur.gov.ua/content/herbery-z-fanery-ta-inozemnoi-elektroniky-detali-budovy-cherhovoho-rosiiskoho-drona.html",
            "https://www.pravda.com.ua/eng/news/2024/11/18/7485102/",
        ],
    },
}

ASSETS.update(ASIA_ASSETS)
ASSETS.update(EXPANSION_ASSETS)
ASSETS.update(MOUNTED_ASSETS)
ASSETS.update(CARRIER_ASSETS)
ASSETS.update(CREWED_ASSETS)

ASSETS.update(PROJECTILE_ASSETS)
ASSETS.update(REMAINING_ASSETS)
ASSETS.update(OBSERVATION_ASSETS)
ASSETS.update(RADIO_ASSETS)
ASSETS.update(JAMMING_ASSETS)

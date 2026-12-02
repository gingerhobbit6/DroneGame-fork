"""Iranian aircraft and game vehicle exterior studies, using fixed builders."""

from drone_catalogue_asia import entry


def vehicle(name, builder, wheel_names, configuration, references):
    spec = entry(name, builder, {name: "X" for name in wheel_names}, configuration, references)
    spec.update(category="vehicle", render_directory="vehicles", grounded=True)
    return spec


EXPANSION_ASSETS = {
    "shahed131": entry(
        "Shahed-131", "shahed131_airframe:build_shahed131", {"propeller": "Z"},
        "Dark September 2023 Iranian exhibit Shahed-131, upper-only fins and compact rear housing; approximate dimensions.",
        ["https://commons.wikimedia.org/wiki/File:National_Aerospace_Park_in_September_2023_(13).jpg",
         "https://www.govinfo.gov/content/pkg/GOVPUB-D5_200-PURL-gpo247709/pdf/GOVPUB-D5_200-PURL-gpo247709.pdf"]),
    "mohajer6": entry(
        "Mohajer-6", "iran_recon:build_mohajer6", {"propeller": "Z"},
        "Reconnaissance exterior with empty pylons, twin booms and landing gear; approximate dimensions.",
        ["https://commons.wikimedia.org/wiki/File:Mohajer-6_(2).JPG",
         "https://commons.wikimedia.org/wiki/File:Mohajer-6_(8).jpg",
         "https://www.oh3ac.fi/Iran_Drones_UAVs.pdf"]),
    "ababil2": entry(
        "Ababil-2", "iran_recon:build_ababil2", {"propeller": "Z"},
        "Red and white single-fin Ababil-2 at Kish 2016, approximate scale and no invented sensor fit.",
        ["https://commons.wikimedia.org/wiki/File:Ababil-2.jpg",
         "https://commons.wikimedia.org/wiki/File:Ababil_UAV.jpg"]),
    "hilux": vehicle(
        "Toyota Hilux", "hilux_vehicle:build_hilux", ("wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr"),
        "Eighth-generation double-cab stock pickup, olive game finish and empty load bed.",
        ["https://media.toyota.co.uk/vehicles/hilux-archive-2016/",
         "https://media.toyota.co.uk/images/hilux-invincible-exterior-static-2016-2019/"]),
    "patria": vehicle(
        "Patria 6x6", "patria_vehicle:build_patria", ("wheel_fl", "wheel_fr", "wheel_ml", "wheel_mr", "wheel_rl", "wheel_rr"),
        "Six-wheeled armoured transport with closed hatches and empty roof mounting area.",
        ["https://www.patriagroup.com/products-and-services/protected-mobility/wheeled-mobility/patria-6x6"]),
    "mule": vehicle(
        "Mule UGV", "mule_vehicle:build_mule", (),
        "Representative uncrewed cargo carrier in the Milrem THeMIS class, empty deck and static tracks.",
        ["https://milremrobotics.com/themis-family/"]),
    "gun_skyranger": vehicle(
        "Skyranger 30 on Boxer", "boxer_skyranger:build_skyranger",
        tuple(f"wheel_{axle}{side}" for axle in range(1, 5) for side in ("l", "r")),
        "Photographed Boxer 8x8 with static Skyranger 30 exterior; approximate external artwork.",
        ["https://www.artec-boxer.com/fileadmin/user_upload/product-brochures/Update/Artec-BOXER-Skyranger-30-brochure.pdf"]),
    "gun_gepard": vehicle(
        "Gepard", "gepard_vehicle:build_gepard", (),
        "German-pattern Gepard exterior from KNDS and 2015 exhibition photographs; static tracks and cosmetic turret.",
        ["https://knds.com/de/produkte/systeme/gepard",
         "https://commons.wikimedia.org/wiki/File:Flugabwehrkanonenpanzer_Gepard.jpg"]),
    "missile_hvm": vehicle(
        "Stormer HVM", "stormer_vehicle:build_stormer", (),
        "Photographed Stormer HVM exterior with eight closed canisters and static tracks.",
        ["https://www.army.mod.uk/learn-and-explore/equipment/artillery-and-air-defence/starstreak-high-velocity-missile/"]),
    "missile_skysabre": vehicle(
        "Sky Sabre Land Ceptor", "skysabre_vehicle:build_skysabre",
        tuple(f"wheel_{axle}{side}" for axle in range(1, 5) for side in ("l", "r")),
        "UK Land Ceptor launcher vehicle selected from primary photographs, closed exterior only.",
        ["https://www.army.mod.uk/learn-and-explore/equipment/artillery-and-air-defence/land-ceptor/",
         "https://www.army.mod.uk/media/23638/screenshot-2023-09-05-at-184142.png",
         "https://www.mbda-systems.com/land-ceptor-target-latest-success-mbdas-camm-interceptor"]),
}

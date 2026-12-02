"""Fixed authoring entries for the remaining default mounted assemblies."""

from drone_catalogue_expansion import vehicle


PICKUP_WHEELS = ("wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr")


def mounted(name, builder, wheels, configuration, references):
    spec = vehicle(name, builder, wheels, configuration, references)
    spec["category"] = "ground-system"
    return spec


MOUNTED_ASSETS = {
    "jammer_jupiter": mounted(
        "K-CEMA Jupiter on representative Hilux", "jammer_vehicles:build_jammer_jupiter", PICKUP_WHEELS,
        "Photographed K-CEMA Jupiter equipment exterior on an illustrative Hilux carrier; the exact installation is not verified.",
        ["https://www.daloindustrydays.com/products/product/kirintec-kcema-jupiter",
         "https://www.kirintec.com/wp-content/uploads/2023/05/Kirintec-Product-Catalogue-0323-WEB.pdf"]),
    "jammer_sf": mounted(
        "Sensofusion jammer on representative Hilux", "jammer_vehicles:build_jammer_sf", PICKUP_WHEELS,
        "Photographed Sensofusion jammer enclosure with decorative covers, on an illustrative Hilux carrier; approximate equipment scale.",
        ["https://sensofusion.com/military/"]),
    "laser_rfdew": mounted(
        "RapidDestroyer demonstrator", "rapid_destroyer:build_rapid_destroyer", PICKUP_WHEELS,
        "Photographed 2024–25 RFDEW demonstrator on an approximate MAN-style 4x4 carrier; fixed exterior display.",
        ["https://www.gov.uk/government/news/british-soldiers-successfully-test-drone-killer-radiowave-weapon-for-first-time",
         "https://assets.publishing.service.gov.uk/media/679caf373bd16ee4b57adf13/Desider_Edition_194__January_2025.pdf",
         "https://www.gov.uk/government/news/british-soldiers-take-down-drone-swarm-in-groundbreaking-use-of-radio-wave-weapon"]),
    "radar_giraffe": mounted(
        "Giraffe 1X on representative Hilux", "giraffe_vehicle:build_giraffe", PICKUP_WHEELS,
        "Giraffe 1X photographic radar exterior on representative Hilux carrier; the Saab product-sheet pickup is a different vehicle.",
        ["https://www.saab.com/globalassets/event/laad/giraffe-1x-product-sheet-250219.pdf",
         "https://www.saab.com/globalassets/cision/images/20251028-en-5242113-1.jpg",
         "https://www.saab.com/products/giraffe-1x",
         "https://media.toyota.co.uk/vehicles/hilux-archive-2016/"]),
    "missile": mounted(
        "Coyote fixed-site launcher", "coyote_site:build_coyote", (),
        "Photographed tan four-cell Coyote fixed-site pallet with mast, replacing the game's generic trailer; closed static exterior only.",
        ["https://www.rtx.com/raytheon/what-we-do/integrated-air-and-missile-defense/coyote",
         "https://prd-sc102-cdn.rtx.com/raytheon/-/media/ray/what-we-do/integrated-air-and-missile-defense/coyote/coyote_rtn_1920x1080.jpg"]),
    "missile_l": mounted(
        "NASAMS deployed launcher", "nasams_launcher:build_nasams", (),
        "Photographed green six-canister NASAMS deployed pallet with stabiliser posts; closed static exterior and approximate dimensions.",
        ["https://www.defensa.gob.es/agredwas/en/multimedia/fototeca/20160216_Lanzador_del_sistema_NASAMS.html",
         "https://www.defensa.gob.es/agredwas/en/Galerias/novedades/img/20160216_Lanzador_del_sistema_NASAMS.jpg"]),
    "missile_rr": mounted(
        "Rapid Ranger on VAMTAC ST5", "rapid_ranger:build", PICKUP_WHEELS,
        "UROVESA-photographed VAMTAC ST5 with Rapid Ranger; approximate exterior, olive display covers and fixed equipment.",
        ["https://urovesa.com/en/vamtac/defence-and-security/ST5",
         "https://urovesa.com/assets/images/uploads/2021/10/25/vamtac-st5-defensa-seguridad-lanzamisiles-multimision.jpg",
         "https://www.thalesgroup.com/en/solutions-catalogue/defence/rapidranger"]),
    "laser_s": mounted(
        "LOCUST on Oshkosh JLTV", "locust_vehicle:build", PICKUP_WHEELS,
        "Photographed December 2025 two-door JLTV AMP-HEL second increment with LOCUST, sand finish and closed cosmetic front covers.",
        ["https://www.avinc.com/2025/12/18/av-delivers-jltv-mounted-locust-laser-weapon-systems-to-u-s-army/",
         "https://www.avinc.com/wp-content/uploads/2026/04/av-amp-hel-jltv__banner.jpeg?quality=100",
         "https://oshkoshdefense.com/vehicles/light-tactical-vehicles/jltv/"]),
    "gun_l": mounted(
        "Skynex Revolver Gun Mk3 pallet", "skynex_pallet:build_skynex", (),
        "Photographed olive Revolver Gun Mk3 on compact ISO1D pallet with grounded feet; fixed closed exterior, no trailer.",
        ["https://www.rheinmetall.com/en/products/air-defence-systems/networked-air-defence-skynex",
         "https://www.rheinmetall.com/Rheinmetall%20Group/brochure-download/Air-Defence/D712e0524-Oerlikon-Revolver-Gun-Mk3.pdf"]),
    "missile_paladin": mounted(
        "Terrahawk Paladin DROPS assembly", "paladin_pallet:build_paladin", (),
        "Photographed green deployed MSI DROPS flatrack configuration with fixed exterior equipment, replacing the generic trailer.",
        ["https://www.msi-dsl.com/products/msi-ds-terrahawk-vshorad/",
         "https://www.msi-dsl.com/wp-content/uploads/2022/10/Terrahawk-Paladin-Image-5-444x533.jpg",
         "https://www.msi-dsl.com/wp-content/uploads/2022/10/Terrahawk-Paladin-Image-6.jpg"]),
    "interceptor_l": mounted(
        "Merops AS3 on representative Hilux", "hilux_mounted:build_interceptor_l", PICKUP_WHEELS,
        "Current white AS3 photographic exterior on an illustrative Hilux support; NATO's photographed pickup was a Ford Ranger.",
        ["https://www.perennialautonomy.com/",
         "https://www.perennialautonomy.com/images/system-as3.jpg",
         "https://www.perennialautonomy.com/images/system-as3-scale.jpg"]),
    "gun_s": mounted(
        "L7A2 on representative Hilux", "hilux_mounted:build_gun_s", PICKUP_WHEELS,
        "British Army photographic L7A2 exterior on a representative fixed Hilux bed pedestal; no crew or internal mechanisms.",
        ["https://www.army.mod.uk/learn-and-explore/equipment/small-arms-and-support-weapons/general-purpose-machine-gun/"]),
    "gun_50": mounted(
        "L111A1 on representative Hilux", "hilux_mounted:build_gun_50", PICKUP_WHEELS,
        "British Army photographic L111A1 exterior on a representative fixed Hilux bed pedestal; no crew or internal mechanisms.",
        ["https://www.army.mod.uk/learn-and-explore/equipment/small-arms-and-support-weapons/heavy-machine-gun/",
         "https://des.mod.uk/des-awards-fn-uk-20m-contract-to-upgrade-uk-armed-forces-heavy-machine-gun/"]),
    "gun_hmg": mounted(
        "Remote station on representative Hilux", "hilux_mounted:build_gun_hmg", PICKUP_WHEELS,
        "Generic closed 12.7mm remote station with Kongsberg photographic exterior cues, on an illustrative Hilux; no exact RS4 integration claimed.",
        ["https://www.kongsberg.com/what-we-do/defence-and-security/remote-weapon-systems/protector-rs4/",
         "https://media.toyota.co.uk/vehicles/hilux-archive-2016/"]),
    "interceptor_s": mounted(
        "DroneHunter F700 trailer display", "dronehunter_trailer:build_dronehunter_trailer", ("wheel_left", "wheel_right"),
        "Photographic F700 exterior parked on an explicitly representative utility trailer; static propellers and closed storage case.",
        ["https://fortemtech.com/products/dronehunter-f700/"]),
}

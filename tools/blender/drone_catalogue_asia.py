"""China and commercial exterior studies, with static lazy builder references."""

QUAD = {key: "Y" for key in ("rotor_fl", "rotor_fr", "rotor_rl", "rotor_rr")}


def entry(name, builder, motions, configuration, references):
    return {"name": name, "build": builder, "motions": dict(motions),
            "configuration": configuration, "references": references}


ASIA_ASSETS = {
    "ch901": entry(
        "CH-901", "ch901_airframe:build_ch901", {"propeller": "Z"},
        "Zhuhai 2018 tandem-wing exhibit with optical nose; approximate 1.2 m length and span, unverified scale.",
        ["https://news.jstv.com/a/20181110/1541834039843.shtml",
         "https://www.armyrecognition.com/archives/archives-land-defense/land-defense-2018/china-defense-industry-presents-ch-901-suicide-drone-at-sofex-2018"]),
    "feilong300d": entry(
        "Feilong-300D", "china_delta:build_feilong300d", {"propeller": "Z"},
        "Zhuhai 2024 photographed FL-300D exhibit; approximate external proportions and scale.",
        ["https://www.maphotosg.com/airshow-china-2024/",
         "https://www.cna.com.tw/news/aopl/202509250139.aspx"]),
    "sunflower200": entry(
        "Sunflower-200", "china_delta:build_sunflower200", {"propeller": "Z"},
        "Advertised 2023 solid-nose appearance from a photographed vendor placard; claimed 3.2 by 2.5 m envelope, lower-confidence reference.",
        ["https://en.defence-ua.com/news/china_shows_a_shahed_136_copy_called_sunflower_200_and_its_serious_threat-7648.html"]),
    "asn209": entry(
        "ASN-209", "china_recon:build_asn209", {"propeller": "Z"},
        "Red and white CATIC exhibition configuration, twin booms and pusher propeller.",
        ["https://web.archive.org/web/20130916203220/http://www.catic.cn/indexPortal/home/index.do?cid=744&ckw=FWUAV&cmd=goToChannel&columnType=102&columnid=1912&cpid=1651&dataid=4291&likeType=view"]),
    "skywalker": entry(
        "Skywalker hybrid VTOL", "china_recon:build_skywalker", {"propeller": "Z", **QUAD},
        "Photographed Wuhan commercial hybrid, four lift rotors and nose propeller; approximate 3 m span.",
        ["https://militarnyi.com/en/news/chinese-drone-maker-introduces-uav-controlled-by-fiber-optics/"]),
    "asn301": entry(
        "ASN-301", "china_delta:build_asn301", {"propeller": "Z"},
        "Pale grey Eurosatory 2024 ASN-301 exterior with tan nose; approximate 2.2 m span and 2.5 m length.",
        ["https://www.securitymagazin.cz/english/iranian-kamikaze-martyr-uav-shahed-136-1404072667.html",
         "https://app.xinhuanet.com/news/article.html?articleId=6d555058-9f54-4af4-a612-329c520f3919",
         "https://www.armyrecognition.com/archives/archives-land-defense/2017/defense-industry-of-china-unveils-asn-301-anti-radiation-uas-unmanned-aerial-system-at-idex-12602173"]),
    "wingloong2": entry(
        "Wing Loong II", "china_recon:build_wingloong2", {"propeller": "Z"},
        "Dubai 2017 photographed Wing Loong II, empty pylons, approximate 20.5 m span.",
        ["https://commons.wikimedia.org/wiki/File:Wing_Loong_II_side_view.jpg",
         "https://commons.wikimedia.org/wiki/File:Wing_Loong_II_fron_view.jpg",
         "https://www.xinhuanet.com/english/2017-02/28/c_136089591.htm"]),
    "mavic3": entry(
        "DJI Mavic 3", "dji_compact:build_mavic3", QUAD,
        "Stock Mavic 3 with original dual camera, unfolded with propellers.",
        ["https://www.dji.com/mavic-3/specs"]),
    "mavic3t": entry(
        "DJI Mavic 3T", "dji_compact:build_mavic3t", QUAD,
        "Stock Mavic 3 Enterprise thermal variant with its three-sensor camera.",
        ["https://enterprise.dji.com/mavic-3-enterprise/specs"]),
    "mavic3pro": entry(
        "DJI Mavic 3 Pro", "dji_compact:build_mavic3pro", QUAD,
        "Stock Mavic 3 Pro with larger triple camera, unfolded with propellers.",
        ["https://www.dji.com/mavic-3-pro/specs"]),
    "mini4pro": entry(
        "DJI Mini 4 Pro", "dji_compact:build_mini4pro", QUAD,
        "Stock Mini 4 Pro exterior, unfolded with propellers.",
        ["https://www.dji.com/mini-4-pro/specs"]),
    "matrice30t": entry(
        "DJI Matrice 30T", "dji_enterprise:build_matrice30t", QUAD,
        "Stock M30T enterprise quad with the thermal camera housing.",
        ["https://enterprise.dji.com/matrice-30/specs"]),
    "matrice300": entry(
        "DJI Matrice 300 RTK", "dji_enterprise:build_matrice300", QUAD,
        "Stock M300 RTK with optional commercial Zenmuse H20T camera and landing legs.",
        ["https://enterprise.dji.com/matrice-300/specs", "https://enterprise.dji.com/zenmuse-h20-series"]),
    "agrast30": entry(
        "DJI Agras T30", "dji_agras:build_agrast30", {f"rotor_{i}": "Y" for i in range(1, 7)},
        "Stock six-rotor agricultural airframe with tank, legs and exterior spray fittings.",
        ["https://www.dji.com/t30/specs"]),
    "evomax4t": entry(
        "Autel EVO Max 4T", "autel_airframes:build_evomax4t", QUAD,
        "Original grey Max 4T with Fusion 4T camera, excluding later V2/XE changes.",
        ["https://shop.autelrobotics.com/pages/evo-max-4t-aircraft"]),
    "evo2t": entry(
        "Autel EVO II Dual 640T V3", "autel_airframes:build_evo2t", QUAD,
        "Grey Dual 640T V3 thermal configuration, unfolded with propellers.",
        ["https://www.autelrobotics.com/productdetail/evo-ii-dual-v3/"]),
    "fpv7inch": entry(
        "7-inch FPV category", "cots_fpv:build_fpv7inch", QUAD,
        "Original representative category, 177.8 mm propeller sweep; no payload.",
        ["https://iflight-rc.eu/en/products/chimera7-pro-v2-o4-gps"]),
    "fpv10inch": entry(
        "10-inch FPV category", "cots_fpv:build_fpv10inch", QUAD,
        "Original representative category, 254 mm propeller sweep; no payload.",
        ["https://www.blue-bird.tech/en/products/fpv-drone-horror-10-by-bluebird/"]),
    "fpv13inch": entry(
        "13-inch FPV category", "cots_fpv:build_fpv13inch", QUAD,
        "Original representative braced frame, 330.2 mm propeller sweep; no payload.",
        ["https://www.blue-bird.tech/en/products/fpv-drone-horror-13-by-bluebird/"]),
    "fpvlastmile": entry(
        "FPV secondary-camera illustration", "cots_fpv:build_fpvlastmile", QUAD,
        "Representative 7-inch frame with illustrative closed secondary camera, not a product replica.",
        ["https://iflight-rc.eu/en/products/chimera7-pro-v2-o4-gps"]),
}

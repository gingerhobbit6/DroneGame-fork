"""Camera and acoustic exterior studies. Enclosures and stands are not specifications."""


JAEGAR = "https://view.motorolasolutions.com/silent-sentinel"
BOSON = "https://oem.flir.com/en-gb/products/boson/"
OPHIR = "https://www.ophiropt.com/en/p/motorized-80-1200mm-f-5.5-mwir-hd-zoom-lens/supir-80-1200-mm-f-5.5-motorized-mwir-zoom-imaging-lens/contact-us/ir-optics"
ZVOOK = "https://www.zvook.tech/en"
ZVOOK_CATALOGUE = "https://storage.thedigital.gov.ua/files/5/d5/7db5c44820f426100e612c320e39cd52.pdf"


def observation(name, builder, configuration, references, height=1.2):
    return {
        "name": name, "build": builder, "motions": {}, "category": "equipment",
        "grounded": True, "render_directory": "equipment", "configuration": configuration,
        "references": references,
        "equipment": {"head": "equipment_head", "support": "equipment_mount",
                      "mountHeight": height, "mode": "mast"},
    }


OBSERVATION_ASSETS = {
    "camera": observation(
        "Generic EO/IR surveillance director", "equipment_optical:build_camera",
        "Representative dual-pod EO/IR director using the photographed Silent Sentinel Jaegar enclosure language. "
        "Not an exact Jaegar model or verified camera combination; compact illustrative inspection tripod.",
        [JAEGAR, "https://media.ceros.com/motorolasolutions/images/2025/03/19/ca0e639cf313cf03ae644a56186d7a9f/jaeger.png"]),
    "camera_s": observation(
        "Boson 640 camera in representative housing", "equipment_optical:build_camera_s",
        "Photographed 36 mm Boson lens exterior in an original illustrative outdoor housing and pan/tilt bracket. "
        "FLIR sells a camera core, not this complete enclosure. Bare-core and housing dimensions must not be confused.",
        [BOSON, "https://oem.flir.com/globalassets/imported-assets/image/20640a012---product-image-prc-refl-600px.png/constrain-247x0-1068241904.png"]),
    "camera_l": observation(
        "Large MWIR director with Ophir-class optics", "equipment_optical:build_camera_l",
        "Representative Jaegar-like dual director with a 268 mm thermal front assembly based on Ophir's 80-1200 mm lens. "
        "The outer housing, visible channel, mount and installed lens combination are illustrative, not verified integration.",
        [JAEGAR, OPHIR, "https://www.ophiropt.com/medias/sys_master/opresources/h6c/h1d/9954124759070/LongRangeBrochue/LongRangeBrochue.pdf"]),
    "acoustic_s": observation(
        "ZVOOK NW0 acoustic sensor", "equipment_acoustic:build_acoustic_s",
        "Approximate January 2026 photographed grey fabric-covered short cylindrical sensor on a black U bracket. "
        "Dimensions, tripod and cable routing are illustrative. Source is the maker's photograph republished with attribution.",
        [ZVOOK, "https://www.facebook.com/share/p/1DMxf3J2NF/",
         "https://dev.ua/en/news/ukrainska-kompaniia-zvook-stvoryla-akustychnyi-sensor-dlia-vyiavlennia-fpv-droniv-za-zvukom-1769187556"]),
    "acoustic": observation(
        "Squarehead Discovair G2+", "equipment_acoustic:build_acoustic",
        "Photographed six-sided acoustic array with microphone ports, centre camera and ribbed rear casting. "
        "Shown horizontally for the manufacturer's hemispheric mode. Port pattern and dimensions are approximate.",
        ["https://www.sqhead.com/defense", "https://www.sqhead.com/drone-detection",
         "https://images.squarespace-cdn.com/content/v1/63bec14f17eaec47e039c5aa/409b6a39-efeb-48cb-9f8b-6616beab3a15/array-in-arms.jpg"]),
    "acoustic_l": observation(
        "ZVOOK parabolic listening station", "equipment_acoustic:build_acoustic_l",
        "Paired dish exteriors and weatherproof enclosure based on ZVOOK's photograph in the Ukrainian government "
        "Incredible Tech catalogue, page 43. Approximate dish size and angles; compact inspection stand replaces the photographed building pole.",
        [ZVOOK, ZVOOK_CATALOGUE, "https://incredibletech.org/defensetech/acoustic-sensors"], 1.5),
}


OBSERVATION_PALETTES = {
    "camera": ((.69, .72, .70), .54, 2801),
    "camera_s": ((.36, .39, .36), .60, 2802),
    "camera_l": ((.72, .74, .72), .54, 2803),
    "acoustic_s": ((.28, .30, .30), .90, 2804),
    "acoustic": ((.48, .43, .29), .72, 2805),
    "acoustic_l": ((.63, .67, .65), .66, 2806),
}

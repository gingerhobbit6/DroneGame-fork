# Remaining jammer artwork

These ten original Blender studies complete the jammer IDs that previously used only procedural game geometry. They depict visible housings and carrying arrangements. They contain no operational electronics, antenna design, wiring specification or changes to jamming behaviour.

The editable sources use metres. Four ground-mounted examples include compact inspection tripods. The live renderer places their detailed heads on the existing adjustable masts or selected carrier. Six personal systems include an original static operator, with the entire figure and equipment under one yaw pivot so aiming cannot detach the device from the hands. The operator reuses the soldier prototype's deterministic vertex-colour camouflage and is part of the equipment artwork, not an extra simulated soldier.

## References and visual decisions

| Game ID | Source inspected | Exterior used and limits |
| --- | --- | --- |
| `jammer` | [DroneShield 2017 product brochure](https://announcements.asx.com.au/asxpdf/20170703/pdf/43kc9x2rqfdl7z.pdf) | Original portable tripod with two weatherproof directional covers. The enclosure styling uses a public product analogue. The complete assembly is illustrative. |
| `jammer_s` | Same DroneShield brochure | Compact single-cover version with a shorter physical stand. The support and package size are artwork choices, not a claim about a named product. |
| `jammer_l` | Same DroneShield brochure | Four vertical weatherproof covers, round upper covers and central junction enclosure. This is a representative site array inspired by the original DroneCannon exterior. |
| `jammer_auds` | [AUDS partner page](https://www.vision4ce.net/34_product-details-AUDS.html), [product photograph](https://www.vision4ce.net/images/products/AUDS_Anti_UAV.png) | Three unequal cylindrical antenna covers, octagonal rear flanges, pan bearing and adjacent optical housing. This early photographed fit differs from later AUDS configurations. The game's separate radar is not duplicated. Scale and stand are approximate. |
| `jammer_neo` | [Kirintec NEO brochure, pages 1–2](https://www.kirintec.com/wp-content/uploads/2022/12/Kirintec-K-CEMA-NEO-A4-0722-WEB.pdf) | A 335 × 95 × 265 mm chassis, raised cross ribs, twin lower battery cases and three visually different antenna covers. The open harness, operator and antenna lengths are illustrative. |
| `jammer_mk4` | [DroneShield dismounted products](https://www.droneshield.com/products-dismounted), manufacturer's side photograph | Broad front cover, moulded side breaks, slanted cooling ribs, accessory rail and rear battery. Dimensions are estimated from the product silhouette. |
| `jammer_skywiper` | [NT Service's 2026 MSPO brochure](https://www.targikielce.pl/storage/file/core_files/2026/8/28/62d0ef8ee3919c3b56f79541c137daa1/SkyWiper-EDM4S-26.v1.pdf), [2025 product sheet](https://ntservice.eu/wp-content/uploads/2025/10/Techninical_specification_EDM4S_v9_EN.pdf) | Rifle-imitation receiver, open shoulder stock, flared rectangular cover, separate cylindrical lower cover, sight and battery. Inspecting the 2026 photograph led to replacing the initial uniform twin-cover shape. Several configurations exist; the selected exterior is labelled in its manifest. |
| `jammer_kvertus` | [Manufacturer-supplied NAUDI product entry](https://naudi.com.ua/products/kvertus-ad-g-6), its side and three-quarter photographs | Broad moulded case, top carrying handle, rear grip, lower battery, diagonal ribs and circular external grille. The case silhouette replaces the old generic rifle shape. Exact dimensions remain approximate. |
| `jammer_dgmk3` | [DroneShield's original 2019 ASX release, pages 2 and 4](https://announcements.asx.com.au/asxpdf/20190715/pdf/446lzqk0qszn9n.pdf) | Smooth angular housing and rear battery, distinct from Mk4's ribbed casing. The device envelope is fitted approximately to the published 470 × 116 × 216 mm dimensions. |
| `jammer_dgtac` | [DroneShield dismounted products](https://www.droneshield.com/products-dismounted), manufacturer's side photograph | Large open front frame, triangular lower cover, cylindrical upper cover, diagonal casing ribs, sight and shoulder stock. Dimensions and original operator pose are approximate. |

Research was checked on 16 November 2026. Reference images are used for visual comparison only. They are not textures, embedded model resources or redistributed game assets. No third-party mesh was downloaded.

## Reproduction and checks

Authoring entries are in `tools/blender/equipment_catalogue_jamming.py`. The three modelling files split shared exterior parts, fixed systems and personal systems. All ten entries have explicit head/support nodes and visual beam anchors. Inspection cameras and matching metadata are in `frontend/src/asset-preview/catalogue-jamming.js`.

The studio and orthographic render reviews found a tripod leg intersecting its electronics case, missing visible AUDS support brackets and flat-colour operator clothing. Corrections move the case clear of the legs, add grounded feet, connect the AUDS optics and antenna rack, and restore the original soldier camouflage. NEO's detail camera looks at the rear pack rather than the front armour.

Side views also exposed handheld devices passing through the operator's chest. The final static poses move the devices forward, place shoulder stocks beside the head and retain hand contact. The Tactical support hand holds its front grip. SkyWiper's sight has a visible mounting block, Kvertus's grip joins its casing, and Mk4/Tactical exterior ribs and frames use dark finishes matching the inspected photographs.

An inspection/runtime comparison exposed a separate glTF material issue: the soldier skin shader's multiplier was omitted by export, producing white faces. These six static operators bake the existing skin tint into their vertex colours and use a direct vertex-colour material. The shared articulated soldier prototype is unchanged.

Checks completed: Python syntax, the ten-entry JavaScript catalogue import, existence of all ten editable Blender sources and inspection GLBs, and matching equipment/emitter metadata. Blender 5.2.4 completed the final exports and generated studio, front and side proofs under `output/equipment/`. Studio and orthographic views were compared against the reference images listed above. All six exported operator skin buffers retain the authored linear colour, with a nearest-vertex error below 0.000001.

The final operator build log is `output/equipment/build-operators-final-tint.log`. Live loading, mounting and compact-asset validation are covered by the integration checks described in [Live model integration](LIVE_MODEL_INTEGRATION.md). No simulation constants, ranges, timing or radio behaviour were changed by these artwork files.

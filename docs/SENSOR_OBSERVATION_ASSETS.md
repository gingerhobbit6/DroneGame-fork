# Optical and acoustic asset studies

These six original Blender studies complete the camera and acoustic entries in the current catalogue. They are exterior game artwork. Camera internals, acoustic geometry, performance and the game's sensor calculations are outside this artwork task. Public references were reviewed on 16 November 2026.

The editable files use metres. The device sits beneath `equipment_head`, with a separate `equipment_mount` inspection tripod. The head pivot is 1.2 m above the inspection floor, or 1.5 m for the large ZVOOK station. These compact stands make the small equipment inspectable. The runtime uses the existing configurable mast or vehicle attachment, while retaining the device's physical dimensions. A 25 m game mast does not enlarge its camera.

## Sources and interpretation

| Game entry | Visible reference and treatment | Explicit approximation |
| --- | --- | --- |
| `camera` | [Silent Sentinel's Jaegar platform](https://view.motorolasolutions.com/silent-sentinel). The manufacturer's image shows a central director with separate rectangular optical pods, projecting sunshades and circular windows. The model uses that enclosure language for the game's generic dual EO/IR head. | This is a representative two-pod camera, not an identified Jaegar configuration. Overall dimensions and mounting hardware are illustrative. |
| `camera_s` | [FLIR Boson](https://oem.flir.com/en-gb/products/boson/) and the manufacturer's 36 mm product photograph. The visible lens has a short stepped black barrel and prominent retaining ring. | Boson is an OEM core. The compact outdoor enclosure, shade and pan/tilt yoke around it are original representative parts, not a FLIR product. |
| `camera_l` | [Ophir's 80–1200 mm lens](https://www.ophiropt.com/en/p/motorized-80-1200mm-f-5.5-mwir-hd-zoom-lens/supir-80-1200-mm-f-5.5-motorized-mwir-zoom-imaging-lens/contact-us/ir-optics) and [lens brochure, page 14](https://www.ophiropt.com/medias/sys_master/opresources/h6c/h1d/9954124759070/LongRangeBrochue/LongRangeBrochue.pdf). Its published 268 mm outer diameter informs the thermal front assembly. Jaegar supplies the comparable outer housing reference. | No claim that this exact Ophir lens is integrated into the photographed Jaegar. The outer housing, visible channel and director are representative. |
| `acoustic_s` | ZVOOK's January 2026 NW0 photograph, originating in [the maker's announcement](https://www.facebook.com/share/p/1DMxf3J2NF/) and reproduced with attribution in [this article](https://dev.ua/en/news/ukrainska-kompaniia-zvook-stvoryla-akustychnyi-sensor-dlia-vyiavlennia-fpv-droniv-za-zvukom-1769187556). The photo shows a short grey fabric-covered drum, reinforced rims and a black U bracket. | The announcement was unavailable through the research tool. The attributed photograph was inspected; no technical performance claims are taken from the article. Dimensions, fabric folds and cable routing are approximate. |
| `acoustic` | [Squarehead's product page](https://www.sqhead.com/defense) and [drone detection page](https://www.sqhead.com/drone-detection). Front and rear photographs show a six-sided plate, microphone openings, a central camera, ribbed rear housing and tripod coupling. The authoring includes 128 visual ports. | Port placement is an illustrative deterministic pattern, not a reconstruction of microphone coordinates. The model uses the manufacturer's documented horizontal hemispheric orientation to match the game's omnidirectional entry. |
| `acoustic_l` | [ZVOOK](https://www.zvook.tech/en) and the maker-supplied photograph on page 43 of the [Ukrainian government Incredible Tech catalogue](https://storage.thedigital.gov.ua/files/5/d5/7db5c44820f426100e612c320e39cd52.pdf). The photograph shows paired parabolic reflectors on a pole with a rectangular weather enclosure. | Dish sizes, relative pointing angles, cable clips and compact inspection tripod are approximate. The photographed building installation is not reproduced. |

## Reference checks during authoring

- Replaced the old simple circular Discovair appearance with the photographed six-sided plate, a thin face, small ports and rear heat-sink ribs. The aperture points upwards in its deployed hemispheric configuration.
- Modelled NW0 as the photographed fabric-covered cylindrical sensor. A box with four horns would be the wrong silhouette for this device.
- Modelled the large ZVOOK entry with acoustic dishes, rather than the earlier generic horn and solar-panel appearance. Its photograph provides no basis for adding a solar panel.
- Kept the Boson optic small within its illustrative environmental housing. A 36 mm lens designation does not imply a 36 cm front window.
- Added separate lens rims, recessed coated windows, housing seams, sunshades, bracket bearings and cable loops to distinguish the three camera sizes in close views.

## Export review and validation

The studio renders for all six assets were inspected against the references above, with front and side views used to check the camera housings, small microphone cradle, thin horizontal array and paired dish installation. This review identified two assembly corrections: a short neck to connect the Discovair's rotated rear coupling to the stand, and pole couplers plus a cable route behind the lower ZVOOK dish. Both corrections preserve the artwork bounds.

The six builders passed Python compilation and a Blender geometry audit after those corrections. The audit checks sibling head/support groups, the authored mount height, identity rotations/scales and evaluated bounds. The preview framing uses those measured bounds. Evidence is in `output/observation/geometry-audit.json`; the final asset export supplies the corrected proof images and runtime validation.

Only original geometry and generated materials enter the exported assets. Reference photographs and brochures remain local research evidence and are not bundled into the game. Fine port patterns, hidden connections and enclosure dimensions remain approximate.

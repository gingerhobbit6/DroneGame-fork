# Radar and radio detector exterior studies

Ten previously procedural-only sensors now have original Blender authoring definitions. Research was checked on 16 November 2026. These are approximate external visual models, not manufacturer CAD or equipment specifications. Public photographs are references only and are not redistributed in the game. Detection, ranges, mast heights and other simulation behaviour are unchanged.

| Game ID | Exterior selected and reference | Scale and uncertainty |
| --- | --- | --- |
| `radar` | [Robin IRIS product sheet](https://www.robinradar.com/hubfs/New%20Website%202024/Resources/Datasheet/IRIS%20Productsheet_070624.pdf), page 3 | 550 mm diameter, 630 mm housing height. Smooth olive cover, metallic retention ring and rounded shoulders. The enclosed scanner does not make the exterior cover rotate. |
| `radar_s` | [EchoGuard product sheet](https://cdn.prod.website-files.com/6a847bd932b6b758ce189d29/6a847bd932b6b758ce18aca1_TS-EchoGuard-Echodyne_6JL.pdf), both pages | The dimension drawing establishes 203 mm width, 163 mm height and 57 mm depth. Separate front window, top ventilation openings, rear fins and a horizontal moulded rib. |
| `radar_a800` | [Blighter A800 Mk 2 sheet](https://blighter.com/wp-content/uploads/2025/10/blighter-a800-mk-2-4d-multi-mode-radar-datasheet-bss-4003-MR.pdf), page 1 photograph | One tan, deep-cased module with three pale antenna windows. Published body envelope 600 × 550 × 270 mm; handles and fasteners approximate. |
| `radar_l` | [SPEXER MkIII sheet](https://dam.hensoldt.net/m/5852392628b8158c/original/Spexer-2000-3D-MkIII-Radar-GBAD-EN.pdf) and [manufacturer gallery](https://www.hensoldt.net/products/spexer-2000-3d-mkiii-land-ground-based-air-defence) | Single olive antenna unit, published 0.6 × 0.5 × 0.16 m envelope. Closed front and rear cooling relief. Installation rail and screw detail approximate. |
| `radar_a400` | [Blighter A400 sheet](https://blighter.com/wp-content/uploads/2025/10/blighter-a400-series-radars-datasheet-bss-1311.pdf), page 1 photograph | One A402 module with upper and lower W20S windows. The 666 × 503 × 128 mm published body excludes antennas and mountings. Export includes approximate protruding windows and a rear service loop. |
| `rf` | [Dedrone RF-360 sheet](https://l.dedrone.com/hubfs/Downloads%20-%20PDFs/DS_RF360-360T_en_web.pdf), page 1 photograph | 300 mm diameter, 405 mm housing height. Rounded lower shell, tapering shoulder and blue identification band. |
| `rf_s` | [Wingman 103/105 sheet](https://mydefence.com/wp-content/uploads/2026/02/MyDefence_Flyer_Wingman_103-105_Q1-2026.pdf), page 1 product photograph | 103 variant with external battery, ribbed front, protected sides and top controls. Body envelope approximately 244 × 96 × 54 mm. Its tripod adapter is illustrative because the actual product is wearable. |
| `rf_elysion` | [HENSOLDT Elysion description](https://www.hensoldt.net/products/elysion-c-uas-shelterised-asset-protection), with [R&S ADD557SR](https://cdn.rohde-schwarz.com.cn/pws/dl_downloads/pdm/cl_brochures_and_datasheets/product_brochure/3608_8534_12/ADD557SR_bro_en_3608-8534-12_v0400.pdf) as the visual analogue | Elysion describes a configurable system, so there is no verified single RF DF enclosure. The explicitly comparable housing has a 1.1 m shallow radome, peripheral fasteners and central whip. This is not a claim that this SKU is installed by HENSOLDT. |
| `rf_l` | [Aaronia IsoLOG 3D DF sheet](https://downloads.aaronia.com/datasheets/antennas/IsoLOG/Aaronia_IsoLOG_3D_Antenna_Array.pdf), page 1 | 960 mm closed dome, roughly 380 mm housing height, bolted flange and shallow metal underside. Antenna elements remain hidden beneath the real weather cover. |
| `rf_airfence` | [Airfence 7 manufacturer photographs](https://sensofusion.com/airfence/) | Photographed finned receiver has a 240 × 65 × 410 mm envelope. The white covert cuboid antenna is shown with it on an illustrative bracket. Antenna dimensions are estimated. |

## Comparison decisions

The manufacturer PDF photographs and product gallery images were inspected before modelling. They changed several assumptions in the previous procedural drawings: IRIS uses a closed radome, Wingman has a ribbed receiver housing rather than twin whips, AARTOS has a sealed dome rather than exposed antenna paddles, and Airfence offers a closed cuboid antenna rather than the previous four-whip frame. The A800 and A400 are visibly different, with three inset windows versus two protruding antenna bars.

The small fasteners, mounting brackets, connector covers, cooling relief and inspection tripods are original approximations. No internal electronics, functional antenna construction or proprietary CAD is included.

## Authoring and runtime contract

Each source has an `equipment_head` group at 1.2 m and a separate `equipment_mount` group containing the short inspection tripod. This keeps device size independent of the game's editable mast height. The renderer substitutes the appropriate mast or carrier and positions the device using the configured mount height.

The four sector radars contain one `equipment_panel` subgroup. Additional panel copies are arranged by the renderer according to the existing panel and sector settings. The IRIS cover and all passive detector housings have no visible rotating parts.

Builders: `tools/blender/equipment_radars.py`, `equipment_rf.py`, and `equipment_radio_parts.py`. Catalogue: `equipment_catalogue_radio.py` and `frontend/src/asset-preview/catalogue-radio.js`. Root integration generates the editable sources, inspection exports, compact derivatives and final comparison renders.

## Generated-model checks

All ten builders passed a headless Blender 5.2.4 build and consolidation check. The four repeated radar panel subgroups contain fewer than 3,000 triangles each before runtime reduction, with four to six material groups. Python compilation and the JavaScript catalogue import also passed.

The generated studio and orthographic proofs were compared with the reference images above. Five models were refined after that review:

- A800: added a short crossplate to close the gap between its housing and mounting collar.
- RF-360: separated the shell cap normals, removing a dark shading band absent from the real product.
- Elysion analogue and AARTOS: replaced sparse profile rings with smoother elliptical radome profiles. The AARTOS stencil was moved clear of the shell.
- Airfence: presented the receiver's identifying cooling face and added its visible bracket connection.

The regenerated proofs confirm these corrections. Proof images are under `output/equipment/<id>-studio.png`, with corresponding front and side views; the original geometry audit is `output/equipment-radio/geometry-check.json`. The models retain approximate fittings, moulding details and installation arrangements. They are recognisable game artwork rather than exact surveyed replicas.

# Orlan-10 and Shahed-136 Blender studies

Current status: version 0.22.0 uses reduced copies in live play and replay. See [Live model integration](LIVE_MODEL_INTEGRATION.md); the original inspection studies and evidence below are retained.

These are original exterior game-art studies, researched on 15 November 2026.
They extend the [Apache experiment](APACHE_ASSET_STUDY.md) with two existing game
types: Orlan-10 and Shahed-136. Each has an editable Blender source, embedded PBR
textures, a self-contained GLB and an interactive Three.js inspection page.

The subsequent [Russian drone collection](RUSSIAN_DRONE_ASSETS.md) adds the six
remaining Russian-origin types and extends this same authoring and preview pipeline.

## Inspect and reproduce

With the usual frontend development server running:

- [Orlan-10](http://127.0.0.1:5199/drones.html?asset=orlan10)
- [Shahed-136](http://127.0.0.1:5199/drones.html?asset=shahed136)
- [Apache](http://127.0.0.1:5199/apache.html)

The aircraft selector changes studies. View controls include top, side and front
views for checking the silhouette, a propeller close-up, manual orbit, wireframe
and a paused-by-default propeller animation. Motion is illustrative, not a
representation of engine speed. These pages are also included in production builds.

| Deliverable | Orlan-10 | Shahed-136 |
|---|---|---|
| Editable source | `art/orlan10/orlan10.blend` | `art/shahed136/shahed136.blend` |
| Runtime asset | `frontend/public/assets/orlan10/orlan10.glb` | `frontend/public/assets/shahed136/shahed136.glb` |
| Export facts and provenance | Adjacent `manifest.json` | Adjacent `manifest.json` |
| Original geometry | `tools/blender/orlan_airframe.py` | `tools/blender/shahed_airframe.py` |
| Rendered views | `output/drones/orlan10-*.png` | `output/drones/shahed136-*.png` |

Using Blender on PATH:

```powershell
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python tools/blender/build_drones.py -- --asset all --render
```

Choose `--asset orlan10` or `--asset shahed136` to rebuild one. Omit `--render`
for exports only. Blender 5.2.4 was used, with the verified portable installation
described in the Apache study. No paid models, add-ons or cloud services are needed.
The `.blend` files retain individually named modelling parts and packed textures;
the GLBs combine static pieces by material while preserving the propeller pivot.
Rendering also produces level orthographic `front-proof` and `side-proof` images,
making shape checks possible without the inspection page's perspective camera.

## Research and variant selection

The target is a recognisable, documented airframe, not an invented combination
of features or a claim to reproduce the newest 2026 production batch. Photographs
are the shape evidence; published overall dimensions establish approximate scale.
Fine contours, panel placements and obscured surfaces remain artistic estimates.

### Orlan-10

- [Ukraine Defence Intelligence, Orlan-10 examined-aircraft record](https://war-sanctions.gur.gov.ua/en/uav/207/), updated 4 May 2026. The declared dimensions give a 3.1 m span and 1.8 m length.
- [Official exporter, Orlan-10E](https://www.roe.ru/en/production/complexes-with-uavs/orlan-10e/?redirect=Y). Useful family identification; the live page was intermittently unavailable. Export-variant specifications are not silently substituted into the game's Orlan-10 simulation.
- [MoD field photograph, 27 August 2020](https://commons.wikimedia.org/wiki/File:Orlan-10_(1).jpg), Mil.ru, CC BY 4.0. Inspected for the frontal proportions, long high wing and nose propeller.
- [MoD catapult photograph, 4 June 2021](https://commons.wikimedia.org/wiki/File:Orlan-10_on_the_launch_catapult.jpg), Mil.ru, CC BY 4.0. Cross-check of the conventional tail and wheel-less airframe.
- [Army-2022 front-quarter photograph](https://commons.wikimedia.org/wiki/File:Orlan-10_UAV_Army-2022_2022-08-20_2287.jpg) and [side photograph](https://commons.wikimedia.org/wiki/File:Orlan-10_UAV_Army-2022_2022-08-20_2288.jpg), Mikhail Lyganov / Mike1979 Russia, 20 August 2022, CC BY-SA 4.0. Inspected for the cowling, apertures, wing joints, lower tailplane and surface finish.
- [MoD flight photograph reproduced by Joint Forces, 22 June 2020](https://www.joint-forces.com/defence-equipment-news/33546-orlan-10-uav-systems-for-kyrgyzstan). Primary photographic evidence for the side profile and a short projection below the forward cowling; the page credits the Russian Federation MoD.

The exhibition photographs are labelled Orlan-10 at source, but appear in some
articles about Orlan-30. Their identity was cross-checked against the MoD and HUR
views. The model is a family-level Orlan-10 visual interpretation, not a certified
reproduction of an exact payload or production block. It has no invented camera
turret or landing wheels.

### Shahed-136

- [Qom front photograph](https://commons.wikimedia.org/wiki/File:2023_IRGC_Aerospace_Force_achievements_Exhibition_in_Qom_(33).jpg), Mohammadreza Jabbari / Tasnim, 16 May 2023, CC BY 4.0. Inspected for the rounded nose, dark circumferential joint and central spine.
- [Kermanshah rear-quarter photograph](https://commons.wikimedia.org/wiki/File:2023_IRGC_Aerospace_Force_achievements_Exhibition_in_Kermanshah_(018).jpg), Behrouz Ahmadi / Fars, 27 September 2023, CC BY 4.0 as recorded on the file page. Inspected for the exposed rear assembly, two-blade pusher, wing seams and fins above and below the wing.
- [GICHD, Explosive Ordnance Guide for Ukraine, third edition](https://www.gichd.org/fileadmin/user_upload/Explosive_Ordnance_Guide_for_Ukraine__GICHD_-_Third_edition__v06_WEB.pdf), printed page 177. External identification reference corroborating roughly 3.5 m length and 2.5 m span.
- [DIA, Iranian UAVs in Ukraine, August 2023](https://www.dia.mil/Portals/110/Documents/News/Military_Power_Publications/UAV_Book.pdf). Search-indexed text corroborates the delta shape and fins extending above and below the wing. Direct download returned HTTP 403, so its images were not claimed as inspected.
- [AFP flight photograph reproduced by Arab News, January 2023 article](https://www.arabnews.com/middle-east/drone-havoc-in-ukraine-puts-irans-asymmetric-warfare-advantage-into-sharp-relief-2236621). Inspected as additional photographic evidence for the underside silhouette and paired slender fittings ahead of the wing edges. The publication date is not asserted to be the photograph's capture date.

The chosen configuration is the baseline piston-propeller Shahed-136 shown in
those photographs. It is not the smaller Shahed-131, the jet-powered Shahed-238
or a claim about the latest Geran modification. There is no added optical turret,
jet inlet, launch booster or display trolley. Exposed rear equipment is decorative
geometry, not a mechanical model.

All reference photographs remain outside the repository. The assets contain
original meshes and procedural textures, with no photograph baked into a texture.
Publicly viewable references are not assumed to be public-domain assets.

## Comparison criteria

| Aircraft | Observed feature | Modelling response |
|---|---|---|
| Orlan | Broad, blunt forward pod, tapering aft body | Smooth variable-width shell instead of a uniform tube |
| Orlan | Very long high wing and conventional tail | 3.1 m span, thin rounded tips, low tailplane and swept fin |
| Orlan | Nose-mounted two-blade propeller | Separate longitudinal pivot with a small hub |
| Orlan | Grey-blue paint and visible cowling openings | Subtle composite finish, restrained seams and dark apertures |
| Shahed | Long rounded nose ahead of swept delta | Separate visible nose projection and shallow central spine |
| Shahed | Black circumferential nose joint | Narrow dark collar following the shell |
| Shahed | Wingtip fins above and below the wing | Both portions included, avoiding a Shahed-131-like silhouette |
| Shahed | Rear two-blade propeller and exposed equipment | Separate pusher pivot and simplified exterior dressing |

The first renders were inspected against the photographs and reviewed separately.
The Orlan initially had a raised rectangular nose plate and small projecting side
fittings. These became rounded cowling openings with recessed backs and fittings.
The Shahed initially had an overly pointed nose and an abrupt wing/body join;
the revised mesh has a rounder tip and blended wing shoulders. Browser inspection
also exposed overlapping surfaces in the Orlan's recesses that were not apparent
in Cycles, prompting a further separation of the cavity lining from the shell.

Alex requested another photographic check. The second pass included the MoD
Orlan flight photograph and the AFP Shahed flight photograph, with an independent
review of the front, side and overhead renders. It led to two further changes:

| Observation | Decision | Confidence |
|---|---|---|
| Shahed has paired slender fittings ahead of the wing edges in both Qom and flight photos | Add two plain solid exterior fittings | High for their presence; dimensions remain approximate |
| Orlan flight photo shows a short projection under the forward cowling, while the model placed it under the tail | Relocate the existing cosmetic rod forwards | Moderate; accessory fit varies between photographed aircraft |
| Orlan fin appears broader in one flight photo but steeper in the exhibition views | Retain the chosen exhibition-style outline | Insufficient evidence for a universal height/chord correction |
| Shahed fins and nose proportions change visibly with camera angle | Retain the revised geometry after checking several views | Plausible visual fit, not a measured three-dimensional reconstruction |

Image-search summaries were not used as identification evidence: some described
the Orlan's visible nose propeller incorrectly. Actual photograph pixels and
attributed source pages guided the decisions. Fine surface details remain
approximate rather than claimed as verified manufacturing features.

## Runtime contract and limits

Both assets use metres, glTF Y up and nose along +Z. Their `propeller` nodes rotate
locally about Z. The Blender source uses Z up and nose along -Y. The preview
chooses from a fixed local asset catalogue, validates geometry, dimensions and
named moving parts, and rejects cross-origin resources. The studio floor, lights
and camera are excluded from the GLB export.

The airframes retain display clearance above their root origin. Before scenario
integration, recentre them on the game's visual anchor and apply its metre-to-scene
conversion; do not treat the inspection-page transform as a simulation position.

The game's current model factories and all deterministic simulation rules remain
unchanged. Adopting these assets in scenarios still requires distance LODs,
appropriate scene scaling and a many-aircraft performance check. Overall shapes
are substantially more detailed than the existing procedural icons, but close-up
photorealism would need better surface-specific UVs, wear maps, markings and
additional reference views. No exact manufacturing accuracy is claimed.

## Validation

Checks on 15 November 2026:

- 464 tests passed across the Apache, drone preview and repository boundary
  suites. These cover trusted asset selection, geometry/material rejection,
  propeller axes, resource disposal and desktop/portrait framing.
- Actual Blender authoring, GLB export, saved `.blend` files and Cycles renders
  passed for both aircraft. Python compilation passed.
- Vite production build passed and includes both inspection pages, with the
  existing large-bundle warning. No production dependencies were added.
- The built production pages passed propeller start/stop, wireframe, five view
  presets, switching between all three aircraft and an Apache compatibility check.
- Desktop 1536 × 1024 and portrait 393 × 852 screenshots were inspected. Overview
  framing fits both aircraft; controls do not overflow or overlap the statistics.
- Development-browser checks passed a deliberately missing GLB followed by retry,
  graphics-context loss during a delayed load, reduced-motion initialisation and
  an unknown query-string asset falling back to the trusted default.
- Independent code/security review checked the local resource boundary, export
  selection, embedded textures, moving-part transforms and invalid-load cleanup.
  It found no remaining blocking code/security issue. `git diff --check` passed.

| Export | Triangles | Meshes | Materials | GLB size | Studio draw calls |
|---|---:|---:|---:|---:|---:|
| Orlan-10 | 14,268 | 9 | 7 | 3.92 MB | 19 |
| Shahed-136 | 17,072 | 8 | 5 | 3.90 MB | 17 |

The final production previews each had a 120-frame desktop sample with median
16.7 ms and 95th percentile 16.9 ms (Orlan) / 16.8 ms (Shahed) between animation
frames, approximately 60 fps on this
machine. This measures browser frame cadence for one displayed asset, including
the studio, not GPU-only time or a many-aircraft game scenario. The normal
production-browser run had no uncaught page errors. A development shader compiler
emitted a floating-point precision warning without preventing rendering.

Full simulation/backend suites and coverage were not rerun for this isolated
asset study. Source changes remain local on `codex/apache-blender-study`, with no
commit or push performed.

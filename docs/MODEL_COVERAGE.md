# Blender model coverage

The current playable catalogues have a model for every drone type, sensor,
effector system and patrol carrier. The collection contains 112 identifiers:

| Catalogue | Models |
| --- | ---: |
| Drone types, including the four generic classes | 35 |
| Sensors | 17 |
| Effector systems and their ground assemblies | 33 |
| Patrol carriers | 10 |
| Crewed aircraft | 7 |
| Flying missiles and interceptor bodies | 10 |
| Total | 112 |

Regular and manpack soldier variants remain in the separate bounded soldier
prototype. Birds, terrain, buildings and decorative scene objects are outside
this equipment catalogue.

## Sources and approximations

All geometry and surface treatments are original project artwork, created with
Blender and exported for Three.js. Reference photographs are not distributed
with the models. These are researched external game models, not surveyed CAD,
photogrammetry, manufacturing designs or exact replicas of every installation.

The final 35 additions are documented by family:

- [Radar and RF sensors](SENSOR_RADIO_ASSETS.md): five radars and five RF detectors.
- [Cameras and acoustic sensors](SENSOR_OBSERVATION_ASSETS.md): six observation heads.
- [Jammers and their operators](JAMMER_ASSETS.md): ten portable, fixed and carried systems.
- [Remaining effectors and generic drones](REMAINING_EFFECTOR_DRONE_ASSETS.md): five ground assemblies and four generic drone classes.

Each asset's inspection manifest identifies the selected configuration, source
URLs and approximations. Elysion is a configurable system family, so its RF
detector uses an explicitly comparable R&S direction-finding housing. Generic
EO/IR and long-lens camera entries use documented comparable outdoor camera
products. The Boson core has a representative weatherproof enclosure. Compact
inspection stands, transit cases and unverified launcher installations are
identified as representative.

## Files and scale

- Editable source: `art/<id>/<id>.blend`, with self-contained materials and one common root. Used textures are packed; NW0 and Airfence use constant PBR materials and modelled detail.
- Inspection export: `frontend/public/assets/<id>/<id>.glb` and `manifest.json`.
- Reduced game copy: `frontend/public/game-assets/<id>.glb`.
- Inspection catalogue: `frontend/src/asset-preview/catalogue.js`.
- Runtime catalogue: `frontend/src/render/asset-catalogue.json`.

Geometry uses metres. Common-root uniform resizing keeps parts and pivots
together. The four generic drones use the game's nominal class spans; named
real-drone assets retain their independently researched dimensions.

New equipment has separate head and support groups. In play, mast-mounted heads
retain their physical dimensions while the existing adjustable mast reaches
the configured height. Compatible carriers combine their detailed body with
the detailed equipment head. Sector radars repeat and arrange their authored
panel according to the configured count and arc. The enclosed IRIS radome does
not visibly spin. Fixed assemblies and carried equipment use their own support
or complete static operator pose. Recorded views use the same composition.

Detailed rendering remains bounded by visibility and cache/instance budgets.
Small, distant or unavailable models keep the existing inexpensive fallback.
The ten configurable carriers now have two to four named mounting positions.
Their models show the fitted equipment, retain one hull per carrier and preserve
recorded loadouts in replay. See [Vehicle mounting](VEHICLE_MOUNTING.md) for
capacities, compatibility and clearance assumptions. Model scale does not change
sensing, weapon range, speed or damage.

## Reproduction and checks

`tools/blender/build_equipment_pack.py -- --asset id,id` creates selected source
and inspection files plus studio, front and side review images. It is run with
Blender's background Python runner and automatic script execution disabled.
`tools/blender/equipment_sources_check.py` checks packed resources, named pivots
and uniform scaling without rewriting sources.

Run `node tools/blender/runtime_assets_prepare.mjs` before the derivative build.
It checks source/inspection metadata and captures input hashes.
`runtime_assets.py -- --asset id,id` generates only the selected compact copies;
`runtime_assets_check.py` independently checks the resulting geometry, rigs,
posed bounds and original hashes. Resume fingerprints include metadata as well
as source and builder files.

Evidence for this completion is under `output/equipment`, with runtime pack
audits under `output/integration/assets`. The original 77 source, inspection and
runtime files have a separate pre-change hash baseline.

The artwork-completion checks on 16 November 2026 passed:

- All 112 compact GLBs passed independent geometry, posed bounds, source-hash and actual production-loader checks. The complete pack is 76,874,544 bytes, loaded on demand. The 35 additions account for 13,950,260 bytes.
- All 35 new Blender sources reopened with their resources intact and resized correctly at 0.25 and 2 times their authored dimensions, without saving over the source files.
- The final runtime/preview regression run passed 412 tests across 15 suites. Nine additional preview suites passed 398 tests in the preceding run, making 810 distinct passing tests across the latest suite runs. The full simulation/backend suites and coverage were not rerun for this artwork completion.
- The running game displayed all 35 additions at the expected close-view metre scale, with no loading errors. A five-system composition retained all eight detailed carrier/equipment objects and their recorded positions and paused poses in replay.
- Independent contact checks covered 40 carrier/mast combinations and 12 ground/carrier operator cases using actual GLB vertices, including transformed positions, headings and enlarged display scales.
- The production build and all 112 built-runtime-file hash checks passed. All 35 new inspection pages plus Orlan-10 and Apache loaded under the normal server's unchanged security headers, with no page errors, console errors or CSP violations. Desktop and portrait controls were exercised on five examples.

`output/equipment/report.json` joins coverage, source and browser evidence.
`runtime-final-tests.log`, `production-build.log` and the three browser logs
retain the check output. The initial preview run's two failures were an invalid
assumption that every asset needed an image texture; the explicit material-only
cases above passed in the final run. The existing large JavaScript chunk build
warning remains. These checks establish local integration, not a target-hardware
battle frame-rate guarantee.

The subsequent mounting milestone changes only the Jupiter and Sensofusion
compact derivatives, separating payload groups that were previously batched
with their hulls. Their full assemblies preserve the original triangle geometry
to within 0.000001 m. All 112 Blender sources and inspection exports, and the
other 110 runtime copies, are unchanged. The current pack totals 76,824,796
bytes. Mounting-specific validation and assumptions are recorded in
`VEHICLE_MOUNTING.md` and `output/mounting`.

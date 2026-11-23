# Iranian drone and vehicle Blender collection

Current status: version 0.22.0 uses reduced copies in live play and replay. See [Live model integration](LIVE_MODEL_INTEGRATION.md); the original inspection studies and evidence below are retained.

This portion of the collection adds the remaining three Iranian drones and
seven core vehicles: three selectable carriers and four complete named
vehicle systems. The [additional mounted-system study](MOUNTED_SYSTEM_ASSETS.md)
covers fifteen further default assemblies requested by Alex's scope approval.
Together with the Chinese, COTS, Russian, Shahed-136 and Apache studies, the
complete inspection catalogue has 54 models.

The outputs are original editable Blender geometry and self-contained GLBs.
They are detailed visual studies. They do not change the battle simulation,
replace its model factories or add working vehicle/weapon systems.

## Inspect

The existing development server serves the shared model viewer on port 5199.
Start it again with:

```powershell
npm --prefix frontend run dev -- --host 127.0.0.1 --port 5199
```

| Iranian drone | Inspection | Selected appearance |
|---|---|---|
| Shahed-136 | [Open](http://127.0.0.1:5199/drones.html?asset=shahed136) | Existing researched pale piston-powered study |
| Shahed-131 | [Open](http://127.0.0.1:5199/drones.html?asset=shahed131) | Dark September 2023 Iranian exhibit, upper-only fins and compact rear housing |
| Mohajer-6 | [Open](http://127.0.0.1:5199/drones.html?asset=mohajer6) | Cream reconnaissance aircraft, twin booms, linking high tail and empty pylons |
| Ababil-2 | [Open](http://127.0.0.1:5199/drones.html?asset=ababil2) | Red/white single-fin Kish 2016 exhibit, forward canards and aft swept wings |

Shahed-131 is a separate airframe, not a scaled Shahed-136. Mohajer-6 has a
different fuselage and landing-gear arrangement from ASN-209. Ababil-2's
single-fin exhibition appearance is kept distinct from Ababil-T and Ababil-3;
the photograph does not establish its sensor fit, so an unsupported gimbal
has not been invented.

| Vehicle | Inspection | Selected appearance |
|---|---|---|
| Toyota Hilux | [Open](http://127.0.0.1:5199/drones.html?asset=hilux) | 2016 eighth-generation Double Cab, olive repaint, empty load bed |
| Patria 6×6 | [Open](http://127.0.0.1:5199/drones.html?asset=patria) | Six-wheeled transport, closed hatches, empty roof mount |
| Mule UGV | [Open](http://127.0.0.1:5199/drones.html?asset=mule) | Representative Milrem THeMIS-class cargo carrier, empty deck |
| Skyranger 30 on Boxer | [Open](http://127.0.0.1:5199/drones.html?asset=gun_skyranger) | Plain green photographed eight-wheel Boxer configuration |
| Gepard | [Open](http://127.0.0.1:5199/drones.html?asset=gun_gepard) | German-pattern exterior, fixed turret and static tracks |
| Stormer HVM | [Open](http://127.0.0.1:5199/drones.html?asset=missile_hvm) | Green tracked vehicle, eight closed exterior canisters |
| Sky Sabre / Land Ceptor | [Open](http://127.0.0.1:5199/drones.html?asset=missile_skysabre) | UK launcher on photographed MAN/RMMV HX77-family 8×8 carrier |

The current game renderer draws Skyranger on its Patria placeholder despite
naming Boxer. This separate Blender model corrects the visual identity to
eight wheels. The live factory is unchanged in this milestone. The additional
mounted-system study covers Rapid Ranger, LOCUST, RapidDestroyer, Merops,
mounted sensors, armed pickups and deployed pallet systems. It distinguishes
photographed carrier configurations from explicitly representative assemblies.

## Photographic research

Each new model was researched using actual image pixels and a selected
configuration. Manufacturer specifications anchor overall scale where
available; they do not establish the shape of every small surface. Exact
URLs, source attribution, inspected local images and uncertainty are recorded
in these files:

- [Shahed-131 research](../output/drones/shahed131-research.md): Fars's
  September 2023 exhibit and DIA's independent visual comparison. The dark
  Iranian airframe is distinct from a Russian Geran-1 finish.
- [Mohajer-6 and Ababil-2 research](../output/drones/iran-recon-research.md):
  identified Fars, Tasnim, Moj and US government photographs, with manufacturer
  leaflet images used carefully to separate variants.
- [Hilux research](../output/vehicles/hilux-research.md): Toyota's 2016 launch
  press pack and front, side, rear and load-bed photographs. Later facelifts
  and the new generation were excluded from the chosen 2016 appearance.
- [Patria research](../output/vehicles/patria-research.md): manufacturer
  brochure and real transport photographs, keeping 6×6 distinct from AMV 8×8.
- [Mule research](../output/vehicles/mule-research.md): Milrem's Cargo product
  views and actual field/exhibition photographs. The game's generic Mule
  category is labelled representative, rather than an exact production replica.
- [Skyranger research](../output/vehicles/skyranger-research.md): ARTEC and
  Rheinmetall photographs, brochures and external dimensional silhouettes.
- [Gepard research](../output/vehicles/gepard-research.md): KNDS photographs
  and Rainer Lippert's 2015 photograph. The game does not define an upgrade
  subtype, so a precise 1A2 configuration is not claimed.
- [Stormer research](../output/vehicles/stormer-research.md): British Army
  photographs and the AFV Society's green vehicle photograph.
- [Sky Sabre research](../output/vehicles/skysabre-research.md): British Army
  and MBDA launcher photographs. A misleadingly labelled image of the separate
  radar vehicle was excluded from launcher geometry.

All meshes and surface maps are original. Temporary reference photographs are
outside the repository, are not embedded in textures and are not bundled with
the assets. Public visibility does not imply a reuse licence. The workflow
uses Blender and the existing local tooling, with no paid asset packages or
new production dependencies.

## Files, scale and resizing

Each asset has:

- `art/<key>/<key>.blend`, editable components and packed original textures.
- `frontend/public/assets/<key>/<key>.glb`, embedded runtime materials and
  batched geometry under one root.
- `frontend/public/assets/<key>/manifest.json`, actual parked-pose bounds,
  counts, selected configuration and references.
- Four Blender comparison renders in `output/drones/` for aircraft or
  `output/vehicles/` for ground vehicles: studio, top, front and side.

Sources use metres, Blender Z up and nose -Y. Exports use metres, Y up and
nose +Z. Uniformly scaling the common root also scales its geometry and
moving pivots. A factor of 0.5 halves all dimensions; a factor of 2 doubles
them. Non-uniform scaling changes the real-world proportions.

The wheeled vehicles have four, six or eight independent wheel pivots with
local X rotation. Tracks, turrets and external equipment remain static. The
viewer hides motion controls for the static tracked models. Motion is an
inspection aid, not a driving or suspension simulation.

Manufacturer figures support Hilux, Patria, Boxer and THeMIS-class overall
scale. Mirrors, aerials, raised equipment, rear steps and barrel pose can make
the complete vertex envelope larger than a published body or roof dimension.
Gepard's turret-roof height is not its radar/aerial height. Stormer and the
selected Sky Sabre configuration retain explicitly estimated dimensions.
Ababil-2's span follows the game's approximate value; a primary measured
drawing for the chosen single-fin exhibit was not established.

The existing battle model pipeline uses `SYSTEM_UNIT_M = 2.2` for system
authoring units and `WORLD.metresPerUnit = 20` for world rendering, plus
tactical readability scaling. These new GLBs are already in metres. Future
integration must convert them once and align attachment/ground anchors;
blindly treating them as existing system-model units would mis-size them.

## Reproduce

```powershell
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python tools/blender/build_drones.py -- --asset hilux --render
```

The existing command name is retained for compatibility. A fixed authoring
catalogue selects aircraft and vehicles and their render directories. No
user-controlled module import or arbitrary resource URL is accepted.

## Validation and remaining work

All ten additions completed studio, top, front and side photographic review.
The resulting corrections include Shahed-131 surface patches, aircraft
landing-gear and propeller contacts, Hilux lamps and wheel wells, Patria
steps, Mule framing, Boxer panels, Gepard wheels/radar, Stormer supports and
Sky Sabre fittings. The research notes record remaining artistic limits.

All sources reopened in metric units with packed resources, editable parts
and the expected moving pivots. Uniform 0.5×/2× root scaling and consolidation
preserved bounds and pivot relationships. A guarded repair corrected 240
inward wheel meshes across eight Hilux-derived sources while checking
coordinates, UV/material associations, bounds, pivots and packed-image hashes.
The runtime exports already had outward normals from consolidation.

The complete 54-model viewer passed 842 tests across nine suites and eight later
targeted export rechecks across two correction passes. Python compilation and
the production build passed; all 54 GLBs and manifests match their production
copies. The existing shared/game bundle-size warning remains.

Production-browser checks passed all ten additions within the 45-model
detailed collection run. They covered motion start/stop where available,
static-model controls, wireframe, five views, selector changes and layouts at
1536 × 1024 and 393 × 852. All 54 catalogue entries loaded with no page,
console, HTTP or request errors in the selector walk. Each new model's
120-frame sample had a 16.7 ms median and a 16.8–16.9 ms 95th percentile.

The [Iranian gallery](../output/drones/iranian-roster.png) includes the existing
Shahed-136 alongside the three new aircraft. The [core vehicle gallery](../output/drones/vehicles-roster.png)
shows all seven initial vehicle studies. These are actual Blender renders,
independently framed rather than shown at a common scale. Source checks are
in the [portability report](../output/drones/source-portability-report.json),
export counts and bounds are in the [collection measurements](../output/drones/model-collection-report.json),
and the [final browser report](../output/drones/collection-browser-final-report.json)
preserves the full coordinated run and two later mounted-system rechecks with
explicit provenance.

Small details remain artistic approximations. Close-up photorealism needs
further shell/profile and material refinement. Before live battle adoption,
add distance LODs, suitable collision proxies, texture budgets and attachment
anchors, then benchmark many simultaneous models. Single-model inspection
performance cannot establish full-scene performance.

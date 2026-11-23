# Chinese and commercial Blender drone collection

Current status: version 0.22.0 uses reduced copies in live play and replay. See [Live model integration](LIVE_MODEL_INTEGRATION.md); the original inspection studies and evidence below are retained.

This collection covers all seven entries labelled `China` and all thirteen
entries labelled `Commercial off the shelf` in the current game catalogue.
The models are original exterior artwork, with editable Blender sources and
self-contained GLB exports. Research began on 15 November 2026.

The shared inspection page also includes the earlier Apache, Russian and
Iranian studies and the vehicle collection. The live battle renderer uses its
existing model factories. Adopting these detailed assets in scenarios remains
a separate integration milestone requiring LODs and larger-scene benchmarks.

## Inspect the models

The existing local development server is on port 5199. To reproduce that
address after restarting it:

```powershell
npm --prefix frontend run dev -- --host 127.0.0.1 --port 5199
```

### China

| Model | Inspection | Selected exterior |
|---|---|---|
| CH-901 | [Open](http://127.0.0.1:5199/drones.html?asset=ch901) | Labelled Zhuhai 2018 exhibit, tandem straight wings, V-tail, optical nose |
| Feilong-300D | [Open](http://127.0.0.1:5199/drones.html?asset=feilong300d) | Grey Zhuhai 2024 exhibit, long rounded nose and ventral endplates |
| Sunflower-200 | [Open](http://127.0.0.1:5199/drones.html?asset=sunflower200) | Advertised 2023 solid-nose appearance, lower-confidence reference |
| ASN-209 | [Open](http://127.0.0.1:5199/drones.html?asset=asn209) | Red/white exhibition aircraft, twin booms and rear pusher |
| Skywalker | [Open](http://127.0.0.1:5199/drones.html?asset=skywalker) | April 2025 hybrid VTOL, four lift rotors plus nose propeller |
| ASN-301 | [Open](http://127.0.0.1:5199/drones.html?asset=asn301) | Pale grey Eurosatory 2024 exhibit, tan nose, fuller rear cowling |
| Wing Loong II | [Open](http://127.0.0.1:5199/drones.html?asset=wingloong2) | Grey Dubai 2017 aircraft, tricycle gear and empty pylons |

### Commercial off the shelf

| Model | Inspection | Selected exterior |
|---|---|---|
| DJI Mavic 3 | [Open](http://127.0.0.1:5199/drones.html?asset=mavic3) | Original dual camera |
| DJI Mavic 3T | [Open](http://127.0.0.1:5199/drones.html?asset=mavic3t) | Enterprise thermal camera, covered accessory port |
| DJI Mavic 3 Pro | [Open](http://127.0.0.1:5199/drones.html?asset=mavic3pro) | Wider triple-camera head |
| DJI Mini 4 Pro | [Open](http://127.0.0.1:5199/drones.html?asset=mini4pro) | Small pale shell, paired forward sensor pods |
| DJI Matrice 30T | [Open](http://127.0.0.1:5199/drones.html?asset=matrice30t) | Stock thermal variant, front/rear motor-height difference |
| DJI Matrice 300 RTK | [Open](http://127.0.0.1:5199/drones.html?asset=matrice300) | Underslung propellers, tall landing gear, optional H20T camera |
| DJI Agras T30 | [Open](http://127.0.0.1:5199/drones.html?asset=agrast30) | Six-rotor agricultural aircraft with tank and spray fittings |
| Autel EVO Max 4T | [Open](http://127.0.0.1:5199/drones.html?asset=evomax4t) | Original grey 4T, Fusion 4T camera |
| Autel EVO II Dual 640T V3 | [Open](http://127.0.0.1:5199/drones.html?asset=evo2t) | Grey thermal V3, distinct two-window pod |
| 7-inch FPV category | [Open](http://127.0.0.1:5199/drones.html?asset=fpv7inch) | Original compact carbon frame and paired aerials |
| 10-inch FPV category | [Open](http://127.0.0.1:5199/drones.html?asset=fpv10inch) | Larger open frame and single aerial |
| 13-inch FPV category | [Open](http://127.0.0.1:5199/drones.html?asset=fpv13inch) | Larger braced frame and blue pack |
| Last-mile FPV illustration | [Open](http://127.0.0.1:5199/drones.html?asset=fpvlastmile) | Representative seven-inch frame with illustrative closed second camera |

The four FPV entries are categories in the game, not four verified product
identities. The last-mile housing does not claim to reproduce a named module.
Commercial models retain stock photographed exteriors even when a game label
describes a modified use. Camera housings and visible fittings are cosmetic.

## Research and photographic checks

Research used actual image inspection, with variant selection before modelling.
The following records contain exact page/image URLs, source attribution,
temporary reference paths, observations and uncertainty:

- [CH-901](../output/drones/ch901-research.md): Jiangsu Television's labelled
  Zhuhai photograph and Army Recognition's SOFEX photograph.
- [Three Chinese delta aircraft](../output/drones/china-delta-research.md):
  independent MAphotoSG/CNA Feilong exhibit photographs; ASN photographs from
  Team SM, CCTV/Xinhua and a Poly Defence credited image; Sunflower placard and
  different later exhibit configurations kept separate.
- [Chinese reconnaissance aircraft](../output/drones/china-recon-research.md):
  archived CATIC dimensions and NWPU brochure; identified Wing Loong II photos
  by Mztourist; the specific Skywalker manufacturer's April 2025 photographs.
- [Compact DJI aircraft](../output/drones/dji-compact-research.md): official DJI
  product images, flight photographs and specifications, including separate
  Mavic 3, 3T and Pro camera arrangements.
- [DJI enterprise and agricultural aircraft](../output/drones/dji-enterprise-research.md):
  DJI product images, manuals and dimensions for the exact models.
- [Autel aircraft](../output/drones/autel-research.md): original Max 4T imagery
  and manual, plus the grey EVO II Dual 640T V3 references. Current V2/XE
  pages were not indiscriminately treated as original Max 4T references.
- [Generic FPV categories](../output/drones/cots-fpv-research.md): five
  manufacturer exterior photographs, with product/category distinctions.

Publicly viewable photographs are not automatically openly licensed. No
reference photograph, third-party mesh or downloaded texture is included in
these assets. Geometry and subtle surface maps are original. Blender and the
existing local pipeline require no paid modelling tools or asset purchases.

Sunflower's selected 2023 appearance comes from an airframe depiction printed
on a photographed vendor placard. It is not independently verified photography
of a production aircraft. Later clear-dome, wheeled exhibit pictures were
inspected but not mixed into that older configuration. Fine details of all
models remain approximations, not photogrammetry or surveyed CAD.

## Scale, resizing and motion

Every source uses metres, and every GLB exports Y up with the nose towards +Z.
The common asset root contains the geometry and moving-part pivots. A uniform
root scale changes their size together. For example, scale 0.5 halves each
dimension; scale 2 doubles it. Texture resolution and geometric detail remain
finite, so extreme close-ups still expose simplifications.

Default size has different confidence by aircraft:

- CATIC's published ASN-209 dimensions and Xinhua's Wing Loong II dimensions
  anchor those large aircraft, approximately 7.5 m and 20.5 m span respectively.
- DJI and Autel manufacturer dimensions anchor the commercial models.
  Folded, unfolded without propellers, and full rotating envelopes are distinct
  measurements. A static pose can be narrower than the complete rotor sweep.
- Generic FPV propeller sweep diameters are nominally 177.8, 254 and 330.2 mm.
  Their frame, pack and aerial proportions are artistic category examples.
- CH-901, Feilong-300D and Skywalker use explicitly estimated external scales.
  Sunflower dimensions are vendor claims. ASN-301's published older dimensions
  are applied approximately to the selected later exhibit configuration.

Export manifests report evaluated vertex bounds in the parked pose. They do
not claim those bounds are a manufacturer's propeller-sweep dimension. Rotor
motion is illustrative and starts paused. Agras has six distinct pivots;
Skywalker has four vertical-axis lift rotors and one longitudinal propeller.

The authoring display height is preserved in the GLB. Before battle adoption,
recentre its visual anchor and apply the game's metre-to-scene conversion
(currently 20 metres per scene unit) once. Existing tactical readability
scaling is a separate presentation decision.

## Files and reproduction

For each catalogue key above:

- `art/<key>/<key>.blend`: editable parts with packed original textures.
- `frontend/public/assets/<key>/<key>.glb`: batched runtime mesh with named
  moving pivots and embedded image data.
- `frontend/public/assets/<key>/manifest.json`: actual bounds, counts,
  configuration and reference URLs.
- `output/drones/<key>-studio.png`, `-top.png`, `-front-proof.png` and
  `-side-proof.png`: actual Blender renders used for visual review.

```powershell
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python tools/blender/build_drones.py -- --asset mavic3pro --render
```

The shared catalogue uses a fixed list of builder modules. The viewer loads
only fixed local asset paths. User query parameters cannot select arbitrary
remote models or filesystem paths. No new production package is required.

## Validation and remaining work

All twenty assets completed four-view photographic comparison and correction.
The fixes include optical-window seating, rotor spacing, shaft and landing-gear
contacts, source face direction and small surface fittings. Exact observations
and final export figures are in the research records above.

All twenty editable sources reopened with packed images and no external font
dependency. Uniform 0.5× and 2× root resizing preserved their geometry and
pivots; mesh consolidation preserved the evaluated bounds. The complete
54-model viewer passed 842 tests across nine suites, followed by eight targeted
rechecks across two later ground-model correction passes. The production build
passed and all 54 GLB/manifest pairs match their production-copy hashes. Python source
compilation passed. The existing shared/game bundle-size warning remains.

Production-browser checks passed all twenty Chinese/COTS models as part of
the 45-model detailed run. They exercised motion start/stop, wireframe, five
views, selector changes, desktop framing at 1536 × 1024 and portrait controls
at 393 × 852. All 54 selector entries loaded with no page, console, HTTP or
request errors in the catalogue walk. Each new model's 120-frame sample had
a 16.7 ms median and a 16.8–16.9 ms 95th percentile. These are single-model
inspection measurements, not a many-aircraft performance result.

The [final browser report](../output/drones/collection-browser-final-report.json)
preserves the complete run and two later ground-model rechecks, with explicit
provenance. The [source portability report](../output/drones/source-portability-report.json)
and [collection measurements](../output/drones/model-collection-report.json)
record the actual artefacts. The [Chinese gallery](../output/drones/chinese-roster.png)
and [COTS gallery](../output/drones/cots-roster.png) show unmodified Blender
renders, independently framed rather than displayed at a common scale.

These are detailed game-art studies. Close-up photorealism would require more
work on shell profiles, fine surface detail, materials and configuration
coverage. LODs, collision proxies, texture budgets and a many-aircraft scene
benchmark are still required before replacing the live battle models.

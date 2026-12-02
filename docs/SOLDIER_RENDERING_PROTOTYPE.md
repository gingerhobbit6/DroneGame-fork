# Regular and manpack soldier prototype

The game now supports a bounded, detailed soldier layer in the existing people renderer. It selects the nearest 128 military figures within 120 metres of the camera. Everyone else keeps the original inexpensive figure. Civilians keep their existing appearance. The People panel controls detailed soldiers and cosmetic manpacks independently.

This is an original illustrative soldier, with helmet, vest, uniform, boots and a simplified rifle. It is not a scan, a named unit's equipment specification or a photorealistic character. The manpack is a visual option, not an extra sensor, radio link, inventory item or mounting slot.

## Files and reproduction

- `art/soldier/soldier.blend`: editable authoring scene in metres.
- `frontend/public/assets/soldier/soldier.glb`: 578,636-byte export, 13,192 triangles including the optional pack.
- `frontend/public/assets/soldier/manifest.json`: bounds, part statistics and limitations.
- `tools/blender/soldier_build.py`, `soldier_geometry.py` and `soldier_surface.py`: reproducible source builders.
- `frontend/people.html`: isolated inspection scene using the production simulation and people renderer, available at `/people.html`.
- `output/people/`: Blender proofs, browser evidence and validation logs.

The body is about 1.748 metres tall. Seven exported rigid parts follow the existing torso, leg, arm, head and hand poses. This preserves walking, taking cover and casualty presentation without adding a skeleton or a separate animation system. The pack follows the torso. Uniform root resizing works in Blender; the runtime uses the same metre-to-world conversion as the original figures.

## Runtime and failure behaviour

`soldier-selection.js` keeps a bounded nearest-person selection. `soldier-detail.js` uses six shared instanced mesh batches, or seven with the pack. Selected original figures are hidden to prevent double rendering. Distant figures, disabled detail and pending or failed asset loads use the original renderer.

The template is loaded lazily from a fixed local asset path. Validation rejects external resource URLs, images, skins, animations, unexpected mesh names, malformed geometry, excessive size or triangle counts, and implausible human bounds. The loader and renderer handle disposal during loading. No production dependency or third-party model was added.

The 128-person cap limits detailed geometry and draw calls. It does not make an arbitrarily large existing population cheap: the original people renderer still submits its own instances, and shadows multiply rendering work. Scene performance must be measured on the target hardware. The new option can be disabled when detail is unnecessary.

## Validation

The focused tests cover real exported geometry, selection limits and distance, enabled/disabled states, load failure, disposal races, walking patrols, cover, casualty replay and scale. Browser checks exercise one figure, 500 people and 25,000 people, with regular/manpack options, near/far cameras, walking, cover, casualties and portrait layout. The 25,000-person scene retained the 128 detailed-person cap.

The editable source passed the packed-resource and 0.5×/2× resizing audit with 115 retained parts. Production-browser checks passed walking, cover, casualty replay, both appearance toggles, camera distance and portrait layout. A forced HTTP 404 retained the original figure, and a reload recovered the detailed model. No page errors occurred. Evidence is in `output/people/source-audit.log`, `production-flow.log`, `production-fallback.log` and `final-portraits.log`.

At 1536 × 1024, after 20 warm-up frames and over 90 measured frames per case:

| Population | Detailed manpack figures | Draw calls | Submitted triangles, including shadows | Median frame | 95th percentile |
|---|---:|---:|---:|---:|---:|
| 500 | 0 | 11 | 650,002 | 16.7 ms | 16.9 ms |
| 500 | 128 | 25 | 4,027,154 | 16.9 ms | 50.0 ms |
| 25,000 | 0 | 11 | 32,500,002 | 183.6 ms | 333.3 ms |
| 25,000 | 128 | 25 | 35,877,154 | 200.0 ms | 266.8 ms |

The 500-person detailed scene had a roughly 59 fps median with visible timing spikes. Both 25,000-person cases were slow, around 5 fps. This exposes the existing population and shadow cost as well as the extra detail cost. The lower 95th percentile in the detailed stress sample is measurement variation, not evidence that detail makes it faster. Separate Claude test workers were active; this was not a quiet-machine or cross-hardware benchmark. Raw samples and process context are in `production-performance.json` and `performance-processes.json`.

The 15 focused people/renderer tests passed again within the final 126-test regression run. These checks use the production renderer in an isolated scene, not an authenticated end-to-end game session or a guarantee for every machine.

## Remaining work

The character needs higher-quality anatomy, fabric, equipment and animation for close-up realism. Further distance levels, shadow budgets and broader battle benchmarks are separate work. Replay still uses the existing casualty-count abstraction; this change does not add a full historical movement recording. Manpack functionality and vehicle mounting capacities are deliberately separate decisions.

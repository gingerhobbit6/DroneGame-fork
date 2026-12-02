# Freddie's BOMBADIL integration

The integration combines the current asset, shared-carrier and air-traffic work with the BOMBADIL fork and upstream review fixes. Rules version `0.24.0` distinguishes this simulation from earlier saves.

## Source revisions

- Upstream `origin/main`: `2e9699b`, including the earlier fork import, patrol planner, engagement rules, field systems, BOMBADIL identity, Run/Controls layout and catalogue sources.
- Freddie's fork: `https://github.com/gingerhobbit6/DroneGame-fork`, `main` at `e06020f`.
- `3451930`, **Limit camera range by haze**: calibrated atmospheric range, zoom handling, geometric classification pixels and the single-tick countdown check.
- `d2d4647`, **Add a team sheet scored on fixed raids, and an option for cued radars**: reproducible raid queues, team comparisons and optional passive radar cueing.

Existing local changes were combined by three-way comparison with their original `1893ca7` base. Existing detailed assets, traffic routes and classification, named mount positions, carrier identities, per-mount settings and replay adapters are retained. No old fork reference digests were copied over the local expectations.

## Camera behaviour

`SENSING.visibility` is 23,000 m. The reference-sized target retains each camera's reference range. Target size and zoom increase geometric reach, after which atmospheric contrast limits detection. Detection probability and noise use the limited range; recognition and identification still use the image's geometric pixel count. Trees, buildings and terrain continue to block optical paths.

This is a simulation approximation. Visibility is assumed, visible and thermal channels share the haze law, and the existing weather/channel factors still apply. It is not a validated atmospheric or operational sensor model. See [Sensors](SENSORS.md) and [Physics and propagation](PHYSICS_AND_PROPAGATION.md).

## Compatibility choices

- Vehicle patrol rows use named `mounts`; foot rows retain their carried `system`, optional `also` and soldier index. Their optional settings list preserves tuning in device order. Legacy vehicle rows remain readable, with mounting settings and prices reconciled when an older rider moves to a smaller position.
- `themis` is the canonical vehicle ID. Legacy `mule` saves and the existing model asset remain supported through aliases.
- Neutral-aircraft classification and hold-fire behaviour remain active alongside engagement exclusions.
- The existing detailed asset collection is retained. New fork systems use their related or procedural models where a dedicated Blender asset is not available.
- Carrier-mounted procedural heads are bounded to assumed radii of 0.22, 0.4 or 0.8 m by mounting class. The hull and mast retain their own dimensions. These are representative visual proxies, not measured product geometry; vertex-based clearance tests include them alongside the detailed assets.
- Radar cueing is an opt-in lab setting. Ordinary games keep their normal radar scanning behaviour. A cue requires a confirmed track heard by a live passive sensor.
- An unfinished fixed raid is excluded from scoring, preventing airborne threats from being counted as stopped.
- The lab keeps Freddie's generic platform groups and experimental limits. Those groups do not establish that a configuration fits one specific carrier's named positions; the in-game carrier editor enforces those physical limits separately.
- Equipment on one named carrier shares destructive strike damage. An unrelated nearby carrier remains independent. Soldiers return to walking speed if their last vehicle is lost.
- The conditions/airspace pane adapts when the viewport is resized, and joins the existing mobile sheet layout. The desktop vehicle caption and purchase column remain within the sidebar.

## Verification

- The final frontend coverage run passed all **3,308 tests across 144 suites**. Coverage was 93.98% statements, 89.15% branches, 93.65% functions and 96.40% lines. Existing thresholds were met without changes. This clean run supersedes the earlier runs made during integration and repair.
- All **479 backend tests** passed with **95.26% branch-enabled coverage**, and all **148 map-builder tests** passed.
- The production build passed. Its existing warning about chunks above 500 kB remains. Dependency installation audited 102 packages with zero reported vulnerabilities.
- Static code-quality and security reviews have no unresolved actionable finding. No formal security scanner was run. Camera haze, radar cueing, unfinished-raid scoring, legacy saves, carrier damage, foot settings and actual mounted-model clearance have regression coverage.
- Browser checks used an isolated database and test account. They exercised rain, civilian traffic, named vehicle placement, detailed models and a running wave. The built game and model gallery loaded under the normal security headers without console errors. Desktop and 393 px mobile layouts were checked, including resizing an open conditions pane.

The checks used task-local Node 22.22.2, verified against the official archive checksum, without changing global Node settings. Evidence is in `output/freddie-integration`, with screenshots at `output/playwright/freddie-bombadil-desktop.png` and `output/playwright/freddie-bombadil-mobile.png`.

The integration is delivered through local `main` and GitHub `origin/main`, preserving both upstream and Freddie's fork history. Editable Blender sources, runtime assets, regression tests and documentation are included; generated validation evidence stays local under the ignored `output/` directory. No production deployment is part of this change.

The isolated test services were stopped. The pre-existing service on port 8200 belongs to another checkout and was left running; it does not serve this build.

# Mounted system exterior studies

Alex confirmed that the vehicle work includes complete mounted systems. A
second check of the default render factories identified fifteen assemblies
beyond the original seven vehicle studies. This covers the default named
configurations, not every optional carrier/equipment pairing in `MOUNTS`.

The source factories are `frontend/src/render/effector-models.js`,
`gun-models.js`, `sensor-models.js` and `system-parts.js`. Their generic truck
and trailer silhouettes are game placeholders, not photographic evidence of
a particular real installation. The new artwork follows identified product
photographs and explicitly labels representative carrier choices.

## Coverage

| Game ID | Complete exterior study |
|---|---|
| `missile_rr` | Rapid Ranger and carrier |
| `laser_s` | LOCUST and carrier |
| `laser_rfdew` | RapidDestroyer demonstrator and carrier |
| `interceptor_l` | Merops/AS3 display on representative Hilux |
| `radar_giraffe` | Giraffe 1X on representative Hilux |
| `jammer_jupiter` | K-CEMA Jupiter on representative Hilux |
| `jammer_sf` | Sensofusion jammer on representative Hilux |
| `gun_s` | L7A2 exterior on representative Hilux |
| `gun_50` | L111A1 exterior on representative Hilux |
| `gun_hmg` | Representative remote weapon station on Hilux |
| `interceptor_s` | Parked DroneHunter F700 display and carrier |
| `missile` | Coyote fixed-site launcher exterior |
| `missile_l` | NASAMS launcher exterior |
| `missile_paladin` | Terrahawk Paladin exterior |
| `gun_l` | Skynex Revolver Gun Mk3 pallet exterior |

The inspected Coyote and Skynex reference configurations are pallet-mounted.
A nearby photograph of a different trailer-mounted product is not evidence
for a Skynex trailer. Verified deployed configurations therefore take
precedence over the old generic game silhouettes. A representative Hilux
mount is an original game-art composition, not a claim that a manufacturer
offers or approves that exact combination.

The separate [Iranian drone and vehicle study](IRANIAN_DRONES_AND_VEHICLES.md)
covers Hilux, Patria, Mule, Boxer Skyranger, Gepard, Stormer and Sky Sabre.
Unchanged containers, tripods and handheld systems outside these default
vehicle-mounted configurations are not additional vehicle models. Optional
mount combinations remain a later scene-composition task.

## Authoring contract

Detailed photographic records are available for
[Rapid Ranger](../output/vehicles/rapid-ranger-research.md),
[LOCUST](../output/vehicles/locust-research.md),
[RapidDestroyer](../output/vehicles/rapid-destroyer-research.md),
[Giraffe 1X](../output/vehicles/giraffe-research.md),
[mounted Hilux variants](../output/vehicles/hilux-mounted-research.md),
[the two jammers](../output/vehicles/jammer-vehicles-research.md),
[DroneHunter](../output/vehicles/dronehunter-research.md),
[Coyote](../output/vehicles/coyote-research.md),
[NASAMS](../output/vehicles/nasams-research.md),
[Skynex](../output/vehicles/skynex-research.md) and
[Paladin](../output/vehicles/paladin-research.md).

These are original, closed exterior visual assets. Equipment is fixed in a
display pose. There are no internal mechanisms, operating electronics or
weapon functions. Where present, independently named wheel pivots are the
only animated assemblies. A parked aircraft on a carrier retains static
propellers. Crew are a separate modelling task.

Sources use metres, Blender Z up and nose -Y. GLB exports use metres, Y up
and nose +Z. Uniform root resizing scales the carrier, equipment and wheel
pivots together. Published body dimensions and the full display envelope
are distinguished; aerials, raised equipment, mirrors and support feet can
extend the latter.

For each ID, the editable source is `art/<id>/<id>.blend`, the runtime model
is `frontend/public/assets/<id>/<id>.glb`, and its `manifest.json` records the
chosen configuration, reference URLs, actual bounds and export counts.
Comparison renders and research records are in `output/vehicles/`.

## Validation

All fifteen models completed studio, top, front and side photographic review.
Additional rear browser detail exposed Jupiter's mirrored control fascia,
which was corrected and compared again. Skynex's final review confirmed that
the repaired pallet surfaces no longer show the side or top corner artefacts.
The linked research notes record the selected photographs, corrections and
remaining artistic uncertainty for each model.

All fifteen sources passed the packed-resource, common-root resizing and
consolidation audits. Independent code/geometry review found source tyre
winding and a few detached supports, which were corrected and rechecked.
The complete viewer passed 842 tests across nine suites, then eight targeted
export rechecks across two photographic correction passes. The production
build passed, with all 54 GLB/manifest pairs matching their production hashes. No new
production dependency was introduced; the existing bundle warning remains.

Production-browser checks passed all fifteen additions within the 45-model
detailed run, covering five views, motion/static controls, wireframe, selector
changes and desktop/phone layouts. The full 54-entry selector walk had no
page, console, HTTP or request errors. The two final corrections passed a
separate recheck against their new production exports. All 45 final 120-frame
samples had a 16.7 ms median and a 16.8–16.9 ms 95th percentile, approximately
60 fps with one model displayed.

The [final browser report](../output/drones/collection-browser-final-report.json)
preserves provenance for the original run and the two replacements. The
[source portability report](../output/drones/source-portability-report.json)
and [54-model production audit](../output/drones/preview-build-assets-54-final.json)
record the final checks. The [mounted vehicle gallery](../output/drones/mounted-vehicles-roster.png)
and [deployed system gallery](../output/drones/deployed-systems-roster.png)
show unmodified Blender renders, independently framed rather than shown at
a common scale.

The asset-loading boundary uses a fixed local catalogue; it does not accept
arbitrary model URLs or builder module paths. Independent code/security
review found no outstanding issue in that boundary. Reference photographs
are not bundled, and the original textures are packed inside the sources.

Version 0.22.0 integrates reduced assemblies into the live battle and replay,
with metre conversion, aiming pivots, visual emitter anchors and bounded
detail loading. Custom mast heights retain the adjustable procedural model.
Collision rules remain the game's abstractions. See [live integration](LIVE_MODEL_INTEGRATION.md)
for validation and remaining limits. These are visual studies with documented
approximations, not surveyed CAD or photographic equivalence.

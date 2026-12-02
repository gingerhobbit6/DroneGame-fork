# Missile and interceptor models and speed audit

This milestone adds six missile exteriors and four interceptor-drone exteriors, plus public-source speed corrections in the live simulation. The art exports are separate from their launcher models. Version 0.22.0 uses reduced copies for nearby in-flight models in live play and replay, with cones retained as distance/loading fallbacks. See [live integration](LIVE_MODEL_INTEGRATION.md) for cache limits and the snapshot-cadence limitation.

## Model coverage

| Game effector | Flying-body asset | Representation and scale confidence |
|---|---|---|
| Sky Sabre | `camm` | Standard CAMM, 3.2 m length and 166 mm body diameter; deployed tail fins. Not CAMM-ER. |
| NASAMS | `amraam` | AIM-120 family, 3.66 m length and 177.8 mm diameter, clipped C-style fins. NASAMS is a launcher system and also supports other missile types. Not AMRAAM-ER. |
| Stormer HVM | `starstreak` | Approximate 1.4 m full-round exterior and three visible dart shapes. No internal detail or stage-separation animation. |
| Rapid Ranger | `lmm` | LMM/Martlet, approximately 1.3 m by 76 mm, forward and aft fins. |
| Coyote launcher | `coyote2` | Turbine-powered Block 2 shape based on RTX exhibit photographs. 1.2 m length is an unverified art estimate. Not folding-wing Block 1 or the new rocket-powered Block 2C+RM. |
| Frankenburg launcher | `frankenburg_mk1` | Mark I, maker's 0.65 m length; other dimensions estimated from the product illustration. |
| Wild Hornets | `sting` | Cylindrical axial quad-rotor interpretation, approximately 0.6 m body. Dimensions are estimates. |
| SkyFall | `p1sun` | BEDEX 2026 P1-SUN exhibit appearance, approximately 0.75 m body. Dimensions are estimates; not JetKiller. |
| Fortem | `dronehunter` | F700 hexacopter with closed net cartridges. Manufacturer envelope approximately 1.98 × 1.63 × 0.69 m with landing gear. |
| MEROPS launcher | `merops` | AS3 Surveyor interpretation from US Army photographs, straight wing, tip plates and pusher propeller. Approximately 0.95 m body and 1.24 m span are estimates. |

The asset manifest contains exact exported bounds, source URLs and configuration limitations. Frozen propellers may produce a smaller bounding box than their swept envelope. Body diameter, fin span, full bounding box and rotor sweep are different measurements.

Geometry and material maps are original. Reference photographs are not bundled. No purchased meshes, paid Blender add-ons or new runtime dependencies are required. The models depict external appearance only. Hidden mechanisms, internal components and engineering details are not represented.

## Photographic comparison

All ten studies were compared with actual public product, exhibit or service photographs and four rendered views. CAMM's rear fins were shortened and darkened against the MBDA launch image. The AMRAAM uses clipped C-style fins, without copying the blue markings of the photographed captive training round. The Starstreak exterior retains the three visible dart shapes from the Thales illustration reproduced by GICHD. LMM's pale nose apertures were flattened after the first render made them look like protruding pods.

The RTX exhibit fixes the Coyote Block 2's blunt pale nose, dark body and swept aft fins. Its display stand is excluded. Frankenburg's product illustration supplies the Mark I silhouette. STING and P1-SUN each use four propellers with axes along the body, rather than a conventional flat quadcopter arrangement. The selected P1-SUN shape and speed refer to the same BEDEX exhibit. Fortem's F700 keeps six rotors and two closed net cartridges, without substituting current F800 photographs. The US Army MEROPS image prompted a conforming access hatch, smaller wingtip plates and a framed nose camera.

These are recognisable exterior prototypes, not photorealistic models or manufacturer CAD. Small fittings, surface finish and obscured shapes remain approximate. Estimated dimensions are explicitly labelled. Proofs and the gallery are in `output/projectiles/`; first-pass renders of corrected models are retained in `output/projectiles/first-pass/`.

## Live speed changes

Values below are metres per **simulation second**, independent of render size. Display rounding does not alter the conversion used in code.

The existing `WORLD.timeScale` remains 5: at the normal 1× playback setting, five simulation seconds pass per real second. Correct physical-unit configuration therefore does not mean wall-clock flight time in this accelerated game. Changing visual scale does not change speed; changing playback speed does change how quickly the flight appears on screen.

| Projectile | Previous | New reference | Evidence and qualification |
|---|---:|---:|---|
| CAMM | 400 | 1,028.2 | British Army/MBDA quote 2,300 mph. Public rounded figure, not a flight average. |
| AIM-120/NASAMS | 400 | 1,361.2 | USAF Museum gives Mach 4 for the AIM-120 family. Applying the air-launched figure to NASAMS is an approximation, not a verified ground-launch profile. |
| Starstreak | 400 | 1,361.2 | Army report on Stormer crews says greater than Mach 4. The general equipment page says greater than Mach 3. Uses the Mach 4 boundary, not a precise maximum. |
| LMM | 400 | 510.5 | Original Thales announcement gives approximately Mach 1.5. |
| Frankenburg Mark I | 200 | 277.8 | Maker says exceeding 1,000 km/h and high subsonic. Uses the stated lower boundary, not an exact maximum. |
| Coyote Block 2 | 150 | 150 | Retained assumption. RTX page reviewed provides no numeric speed. |
| STING | 80 | 77.8 | Maker's 280 km/h maximum. Its 140-170 km/h cruise figure is different. |
| P1-SUN | 80 | 86.1 | Up to 310 km/h on the SkyFall BEDEX exhibit placard. A field operator separately quotes 300 km/h. Variant and payload matter. |
| DroneHunter F700 | 25 | 25 | Fortem explicitly publishes 25 m/s in attack and pursue modes. |
| MEROPS/Surveyor | 78 | 78 | Retained assumption. Primary sources reviewed confirm the product but not a numeric speed. |

Mach conversion uses a fixed **340.3 m/s** reference corresponding approximately to 15 °C sea-level air. Actual sound speed varies with temperature and altitude. This conversion is a declared game convention, not a claim that Mach always means the same metres per second.

The source of truth is `frontend/src/sim/config/projectile-speeds.js`. Existing configuration entries consume those values. Their Figures reference text now includes the qualification and source links, and the speed remains editable. Gun projectiles, including the misleadingly named `missile_paladin` 30 mm gun, are outside this missile/interceptor roster.

The game version is raised from 0.20.0 to 0.21.0 because these intended behaviour changes can alter replay outcomes. The save format itself is unchanged. Previously saved custom speed edits remain explicit overrides; resetting Figures uses the new defaults.

Restoring every old speed in memory reproduces all five original reference digests exactly. The new defaults change only the three MIXED scenarios, which contain STING; Coyote's speed is unchanged and the other changed types are absent. Mixed seed 1 changes from 68 to 54 kills and 40 to 10 site health; seed 7 from 71 to 69 kills and 100 to 40 health. Mixed GNSS seed 42 still kills all 40 drones but ends with US$25,000 less budget. Laser and jammer references are identical. These are individual deterministic runs, not an average performance claim. No probability or damage value was retuned to conceal the speed change. Evidence and the preserved version-0.20 baseline are in `output/vehicles/speed-digest-audit.json` and `reference-digests-020.json`.

## Movement and collision audit

The old 400 m/s cap was justified by comments about jumping over a target between simulation steps. The current simulation already checks the entire travelled segment with `closestOnPath`, so that cap was obsolete. Regression tests cover swept collisions at the actual high-speed references, including a narrow envelope with both step endpoints outside it, plus a near-pass that must not hit.

Configuration is converted from metres to world units once for movement. The renderer uses the simulated projectile position and velocity. There is no separate cosmetic missile speed to adjust. Tests measure settled straight flight over one simulation second for every missile and interceptor type.

This remains a game model, not a validated missile flight simulator:

- Non-gun projectiles begin with an upward velocity at 60% of the reference speed and steer with the existing exponential velocity blend. This is an uncalibrated launch/turn approximation.
- There are no verified thrust, drag, motor-burn, coast, altitude or temperature-dependent flight profiles. Maximum/reference speed is not the time-averaged speed to every target.
- Collision checks use the target position at that update. They do not solve continuous relative motion of both vehicles through the step.
- Starstreak's three contact darts remain one probabilistic round with an abstract hit envelope. Fortem's net capture remains the existing game damage rule. Neither abstraction becomes physically accurate merely by correcting speed.
- Higher speeds affect arrival times, task allocation, salvos and hit probabilities. Earlier balance measurements made with a 400 m/s cap are not validation of the new behaviour.
- Replay currently stores projectile positions rather than full type/orientation metadata. Integrating these models into replay requires extending that contract.

The next flight-fidelity milestone should introduce clearly documented phase profiles only where credible public data exists, improve moving-target collision sampling, and remeasure balance. Do not invent precise motor curves or silently tune speeds down to make gameplay easier.

## References

- [British Army CAMM speed](https://www.army.mod.uk/learn-and-explore/equipment/artillery-and-air-defence/sky-sabre/), [MBDA CAMM data and photograph](https://www.mbda-systems.com/sites/mbda/files/2024-06/2023%20CAMM%20datasheet.pdf).
- [USAF Museum AIM-120 speed](https://www.nationalmuseum.af.mil/Visit/Museum-Exhibits/Fact-Sheets/Display/Article/196742/hughes-aim-120-amraam/), [USAF dimensions](https://www.af.mil/About-Us/Fact-Sheets/Display/Article/104576/aim-120-amraam/), [USAF C/A-B fin comparison](https://www.af.mil/News/Art/igphoto/2000424178/), [Kongsberg NASAMS missile options](https://www.kongsberg.com/what-we-do/defence-and-security/integrated-air-and-missile-defence/nasams-air-defence-system/).
- [British Army Stormer exercise report](https://www.army.mod.uk/news/poland-exercise-shows-nato-s-commitment-to-readiness/), [general Starstreak specification](https://www.army.mod.uk/learn-and-explore/equipment/artillery-and-air-defence/starstreak-high-velocity-missile/), [Thales exterior image reproduced by GICHD, page 135](https://www.gichd.org/fileadmin/uploads/gichd/Publications/GICHD_Explosive_Ordnance_Guide_for_Ukraine_2022_v18.pdf).
- [Original Thales LMM announcement, archived](https://www.globalsecurity.org/military/library/news/2011/04/mil-110413-thales01.htm), [MOD LMM illustration, page 13](https://assets.publishing.service.gov.uk/media/67efe5b1cb0feef57df7e578/March_April_2025_Desider.pdf).
- [Frankenburg Mark I specifications and illustration](https://frankenburg.tech/missile-systems/), [maker's speed statement](https://frankenburg.tech/frankenburg-technologies-demonstrates-first-full-kill-chain-intercept-with-mark-i-missile/).
- [RTX Coyote versions and exhibit photographs](https://www.rtx.com/raytheon/what-we-do/integrated-air-and-missile-defense/coyote).
- [Wild Hornets STING specifications and photograph](https://wildhornets.com/en/sting-interceptor).
- [SkyFall exhibit photograph and placard](https://www.armyrecognition.com/archives/archives-defense-exhibitions/2026-archives-news-defense-exhibitions/bedex-2026/ukraines-skyfall-positions-p1-sun-drone-interceptor-as-scalable-new-option-for-european-air-defense), [Suspilne operator interview](https://suspilne.media/amp/chernihiv/1411232-zbili-2-reaktivnih-bpla-za-4-hvilini-ak-pracue-ekipaz-perehopluvaciv-selbi-na-cernigivsini/).
- [Fortem F700 brief, dimensions and speed on page 2](https://fortemtech.com/assets/pdf/solution-brief-man-portable.pdf).
- [US Army MEROPS photograph and maker identification](https://pit.army.mil/success/gtead-delivers-rapid-counterdrone-capability-natos-eastern-flank/), [Perennial Autonomy](https://www.perennialautonomy.com/).

Sources checked 16 November 2026. Published claims are not independent performance certification.

## Export measurements

| Asset | Triangles | Exported meshes | GLB size (decimal MB) |
|---|---:|---:|---:|
| `camm` | 7,592 | 8 | 3.42 |
| `amraam` | 7,012 | 7 | 3.57 |
| `starstreak` | 6,108 | 5 | 3.60 |
| `lmm` | 7,140 | 6 | 3.57 |
| `coyote2` | 6,688 | 8 | 3.54 |
| `frankenburg_mk1` | 4,476 | 6 | 3.48 |
| `sting` | 5,364 | 14 | 3.42 |
| `p1sun` | 6,080 | 14 | 3.50 |
| `dronehunter` | 4,416 | 19 | 3.40 |
| `merops` | 3,328 | 8 | 3.43 |

The [gallery](../output/projectiles/collection-gallery.html) and [contact sheet](../output/projectiles/collection-gallery.png) show actual Blender renders, independently framed. The material maps dominate these small models' file sizes; shared textures and smaller runtime maps should be considered alongside LODs before live-flight integration.

## Verification

All ten editable sources passed packed-resource, motion-pivot, uniform-resizing and consolidation audits. The production viewer passed each model's controls, five views and desktop/phone checks. The full 77-model selector walk completed without browser errors, and all production GLB/manifest copies match their sources. Reports are in `output/vehicles/source-audit-23.json` and `collection-77-report.json`. The original 54 models are unchanged.

All five reference scenarios were reproduced with the old speeds before adopting the three intentional new digests. `tools/measure-fusion.js` then reproduced all five new reference digests and measured eight scenarios. [Fusion and targeting](FUSION_AND_TARGETING.md) now contains those version-0.21 tables. The measurements show materially different battle outcomes and retain the model's known limitations; they do not independently validate the public speed claims.

Final focused validation passed 152 tests across 14 suites, including all five suites that failed in the initial broad run. The catalogue expectation now includes the new groups. The tasking regression explicitly supplies a refusal and verifies reassignment in one pass, rather than relying on a chance encounter in a seeded battle whose order changed with speed. No tasking production code was changed. Full-run counts, timing failures and rerun evidence are recorded in [the development story](DEVELOPMENT_STORY.md).

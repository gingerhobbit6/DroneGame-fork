# Air traffic and crewed aircraft plan

Status: integrated foundation, 16 November 2026. The root game now has airspace profiles, a seeded traffic scheduler, seven crewed aircraft types, a generic bird, route authoring and non-hostile loss reporting. Airport operations, hostile crewed missions and automatic diversions remain future work.

## Starting point

The separate Claude worktree at `.claude/worktrees/merge-friend-fork` contained neutral birds, a light aircraft and a helicopter, with `none`, `birds` and `busy` settings. Its neutral classification and hold-fire design was audited selectively. The active worktree was not edited or broadly merged.

The root uses one traffic scheduler and the existing drone/tracker lifecycle. Aircraft definitions live separately from the attack catalogue in `frontend/src/sim/config/crewed.js`, so adding aircraft does not change an ordinary attack mix. The older per-wave scheduler was not imported. A 747 uses high-altitude MSL routes rather than helicopter altitude bands.

## Delivered behaviour

- Airspace is available on the start card and through the control panel. Settings lock at the first wave, consistently with the existing scenario design lock. Preparation and sandbox support explicit transit previews of Apache, Dauphin, Chinook, Merlin, A400M, Typhoon and Boeing 747, plus a generic bird.
- Ordinary Civilian rates are 2, 8 or 24 scheduled flights per simulated hour for Sparse, Typical or Busy. The mixture is 65% airliners at 10,500 m MSL and 35% Dauphin helicopters at 350 m AGL. These are scenario assumptions, not measured traffic statistics.
- Grey zone uses one quarter of the selected civilian rate and a closure from simulation seconds 900 to 1800. Wartime has no ordinary civilian flights. Its optional authorised emergency corridor has a 0.5/hour Dauphin rate. Each explicitly selected military type has a separate 1/hour friendly transit. Birds use a separate 6/hour stream regardless of profile.
- Custom routes support 2-16 metre-based waypoints, aircraft types, 0-60 arrivals/hour, 1-8 concurrent flights, AGL/MSL altitude, mission, allegiance, clearance and up to 16 closure intervals. There are at most eight custom routes and 24 traffic actors in total. Consecutive waypoints must be at least 50 m apart. A 747 requires an MSL route at least 6,000 m high. UI and API validate the same finite bounds and catalogue IDs.
- Routes use independent deterministic random streams seeded by scenario seed and route ID. Built-in IDs use a reserved namespace, avoiding collisions with custom routes. Missed, closed or capped arrivals are discarded, with no reopening backlog. Pauses freeze simulation time. The existing first-wave rebuild restarts preparation traffic at run time zero.
- Actors store model, mission, allegiance and clearance separately from sensor classification. A distant sensor can misclassify a crewed aircraft. A sufficiently resolved camera can correct it. Identified crewed aircraft and birds trigger hold fire, cancel active engagement and pending approval requests, and do not retain hostile threat alerts or kill-watch state. Classification uncertainty is illustrative, not an empirically validated sensor confusion model.
- Civilian, friendly and bird losses have separate counters and replay events. None increase hostile kills, enemy-cost savings or escaped-drone totals. Traffic does not prolong an attack wave. Ordinary route egress adds no casualty or escape.
- Profiles and route definitions persist in laydowns and run records. Absent/legacy `none` means Off; `birds` means Off with birds; `busy` becomes Civilian/Busy with birds. Off leaves the combat random stream untouched. Replay snapshots preserve negative traffic IDs, route metadata, allegiance and loss counters.

The panel estimates scheduled arrivals over 30 simulated minutes, including closures. Population caps can reduce actual arrivals. It does not estimate traffic from real airline schedules or regional conflict conditions.

## Transit speeds and evidence

The runtime uses metres per second and a constant horizontal transit speed for each type. The physical model does not simulate aerodynamic performance, wind, fuel, acceleration or combat manoeuvres. Public references were checked on 16 November 2026. Maximum figures are not presented as cruise values.

| Aircraft | Runtime speed | Public reference and qualification |
|---|---:|---|
| AH-64E Apache | 65 m/s | Transit assumption below [Boeing's 150+ knot maximum level-flight figure](https://www.boeing.com/defense/military-rotorcraft/ah-64-apache). |
| AS365N3 Dauphin | 70 m/s | Transit assumption below the [AS365 operator's 140-knot cruise reference](https://www.mcdermottaviation.com/our-aircraft/as365-dauphin/). This is an aircraft-family reference, not a claim about a particular military operator's flights. |
| RAF Chinook | 75 m/s | Transit assumption. [Boeing publishes 291 km/h cruise for the CH-47F family](https://www.boeing.com/defense/military-rotorcraft/h-47-chinook); load, conditions and UK variants differ. |
| Merlin Mk2 | 72 m/s | Transit assumption below the [Royal Navy's 160-knot general speed figure](https://www.royalnavy.mod.uk/equipment/aircraft/merlin), which is not labelled cruise. |
| A400M Atlas | 210 m/s | Approximation within the [French Air Force's Mach 0.68-0.72 cruise range](https://www.defense.gouv.fr/air/nos-aeronefs/nos-avions/airbus-a400m-atlas), assuming a cruise-altitude sound speed of 295.1 m/s. |
| Typhoon FGR4 | 230 m/s | Explicit subsonic transit assumption. The [RAF aircraft reference](https://www.raf.mod.uk/aircraft/current-aircraft/typhoon-fgr41/) identifies the aircraft; this value is not a published maximum or combat-speed claim. |
| Boeing 747-8I | 252.31 m/s | [Boeing airport-planning data](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/747-8_Rev_D.pdf) gives Mach 0.855 cruise for the Intercontinental. Conversion assumes 295.1 m/s sound speed near 11 km. |

Turn rate, climb rate, hit points, acoustic output, radar signature and the bird's 14 m/s speed are separate game assumptions. Visible model dimensions are not used as a measured radar cross-section.

## Remaining scope

Flights turn smoothly and follow bounded altitude changes. If terrain clearance cannot be maintained, the flight leaves the simulation with a route-exit event, rather than generating a crash. All traffic has a two-hour lifetime limit and a 120 km coordinate limit. This is a bounded tactical transit model, not a flight simulator.

Closures cancel future arrivals, not aircraft already in flight. Automatic diversions, hostile crewed missions, take-off/landing, taxiing, airport scheduling, airliner traffic databases and a geographic route-drawing UI are not implemented. The custom editor currently exposes explicit coordinate inputs. Population estimates do not model airport capacity. Military flights must be selected explicitly or authored in a custom route; an aircraft skin never implies hostility.

The remaining sections describe the broader design contract and future extensions.

## Player choices

Choose an **airspace environment** when creating a scenario. Show a short description and an estimated number of civilian crossings over the selected mission duration. The estimate should respond to map size, route layout, closures and intensity.

| Profile | Civilian traffic | Military traffic | Birds |
|---|---|---|---|
| Off | None | Only explicitly scripted aircraft | Independently selectable |
| Civilian | Normal selected routes; occasional general aviation or emergency flights where appropriate | Scenario-defined, not automatically hostile | Independently selectable |
| Grey zone | Reduced or intermittent traffic; route diversions and temporary closures | Scenario-defined movements with potentially uncertain classification | Independently selectable |
| Wartime | Local civilian airspace closed by default; optional authorised evacuation, humanitarian or emergency corridors | Only the friendly/hostile movements authored for the scenario | Independently selectable |
| Custom | Explicit route, intensity, closure and exception settings | Separate settings | Separate setting |

Add an intensity choice of **Sparse / Typical / Busy**, defaulting to Sparse in Grey zone. Wartime defaults to zero ordinary civilian traffic. “Busy” is an intentional training scenario setting, not a prediction of activity over an active battlefield. Avoid filling every map with airliners simply because the model exists.

There is no universal wartime traffic count. Conflict can close airspace locally while causing diversions and congestion elsewhere. [EUROCONTROL's March 2026 assessment](https://www.eurocontrol.int/publication/impact-current-middle-east-crisis-european-aviation) supports modelling closures, reduced flows and rerouting. All numeric rates chosen for the game must be marked as scenario-design assumptions, not inferred real-world traffic statistics.

## Separate appearance, allegiance and what a sensor knows

An aircraft type must not determine allegiance. A 747 can represent an ordinary civilian flight or a specifically authorised movement. A blue Dauphin is not automatically hostile, and a military transport should not be spawned as neutral civilian clutter by default.

Store ground-truth category, allegiance, mission and clearance separately from the track's estimated classification and confidence. Sensors may be wrong. An aircraft skin or known flight plan must not silently give every sensor perfect identification. Friendly-fire and neutral-damage scoring should be explicit and distinct from hostile kills.

## Schedule by simulation time

Replace wave-coupled spawning with a seeded scenario-time scheduler. Traffic should continue sensibly through preparation, pauses, attack waves and gaps. Pausing freezes simulation time. Changing playback speed must not change the number of scheduled flights per simulated hour.

- Define routes with entry/exit gates, waypoints, direction, altitude convention and permitted aircraft classes.
- Assign a rate per simulated hour and a maximum simultaneous population. Draw inter-arrival times from a dedicated deterministic random stream. Keep it independent of combat, birds and cosmetic effects.
- Sample the same schedule from the same scenario seed. Do not roll new traffic when the player changes camera or rendering quality.
- Close or divert routes at explicit scenario times. Discard cancelled arrivals rather than releasing a backlog when a route reopens.
- Spawn beyond the visible boundary where feasible. Despawn after egress; cap lifetime and distance for malformed routes.
- Record scenario-time spawn/despawn and route events for replay. Stable flight IDs must survive selection, track association and replay seeking.

Rates should be authored after measuring map traversal time. For example, if a crossing takes only a minute, a target of one aircraft continuously overhead implies roughly 60 crossings an hour. That is a much busier environment than “one occasional plane”. The UI should expose this consequence through its estimate, rather than a vague density slider.

## Altitude and movement

Use metres and seconds throughout, with explicit altitude above mean sea level (MSL) or above ground level (AGL). Routes for large airliners usually need high-altitude MSL bands and realistic climb/descent restrictions. Helicopter and local light-aircraft routes can use AGL bands with terrain clearance. Do not spawn a 747 into the existing low helicopter band.

Use per-type public flight-speed references with a stated flight phase, then select a plausible scenario speed within that envelope. Published maximum speed is not a normal cruise speed. Smooth turns and vertical transitions; do not teleport headings at waypoints. Landing, taxiing and airport operations are a separate milestone unless a scenario explicitly requires them.

Large high-altitude aircraft may be outside the current tactical map or camera range. Decide whether they are full simulated tracks within a larger airspace volume, or optional visual background traffic with no tactical interaction. Do not display a decorative plane as a sensor-detectable target without implementing the corresponding world position, altitude and track lifecycle.

## Assets and rendering

The available new studies are AS365N3 Dauphin, RAF Chinook, Merlin Mk2, A400M Atlas, Typhoon FGR4 and Boeing 747-8 Intercontinental. Helicopters have rotor pivots; Atlas has four propeller pivots. The clean flight models have no deployable landing gear or control-surface rig.

Load only aircraft needed by the scenario, then share geometry and materials. Use a bounded pool, distance-based detail and simpler distant silhouettes or markers. Give tiny distant aircraft a readable marker without increasing their physical size or radar signature. Do not preload the full asset collection.

Scale, collision envelope, radar signature, acoustic output and sensor classification must remain separate data. The Blender bounding box is an art measurement, not automatically a radar or engagement specification. Aircraft are not generic drone targets merely because they use the same renderer.

## Persistence and compatibility

Version the scenario schema. Migrate old `none`, `birds` and `busy` settings explicitly: preserve their intent and existing scenarios' deterministic behaviour where possible. An old scenario must not suddenly acquire a crowd of new civilian jets.

Persist profile, intensity, route definitions, closures, exceptions and seed. Validate finite speeds/altitudes, bounded route counts and rates, allowed model IDs and reasonable waypoint counts at both API and simulation boundaries. Asset IDs come from a trusted local catalogue, never an arbitrary saved URL.

## Implementation sequence and acceptance

1. Completed: audit and selectively integrate neutral-traffic concepts without merging the active Claude worktree.
2. Completed: versioned profile data, strict API/simulation validation and legacy migration, with Off avoiding scheduler random draws.
3. Completed: independent scheduler, closures, concurrent caps, smooth routes and egress. Dedicated tests exercise seed independence and no post-closure backlog.
4. Completed: mission/allegiance/clearance fields, fallible sensor classification, hold fire, cancellation and distinct loss counters. Dedicated tests exercise the knowledge boundary and scoring.
5. Integrated: aircraft assets through the shared runtime asset loader and simple fallbacks. Visual checks are recorded with the wider asset integration work.
6. Completed: profile selector, custom route controls, optional flights, previews and arrival estimates. React tests cover authoring, validation, wartime closure, first-wave locking and replay counters. Browser checks remain part of the wider integration verification.
7. Verified by focused tests: saved-run determinism with traffic, repeatable arrival identities, legacy migration, normal egress and reset persistence. Snapshot/replay asset integration is checked by the wider integration suites. Representative hardware profiling remains a follow-up; the bounded population alone is not a performance benchmark.

The dedicated traffic tests comprise `air-traffic.test.js`, `air-traffic-classification.test.js` and `air-traffic-ui.test.jsx`. Together their 35 tests pass, including finite-input rejection, independent route streams, capped populations, closure cancellation, physical movement, scoring, saved-run replay, sensor knowledge, active/pending hold fire and settings authoring. The existing saving and conditions suites also passed in the focused 55-test persistence run. Browser hit-testing found that the narrow HUD scroll container clipped the expanded airspace panel. The panel now uses a portal outside that container with explicit pointer events and local form styling, and disappears when the account screen covers the game. Regressions cover the container boundary, keyboard isolation and ordinary open/close controls; production-browser checks verify the live flow.

Vehicle mounting slots and the soldier prototype are independent work. They should not become prerequisites for this scheduler.

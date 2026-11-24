# Bombadil

Bombadil was called Site Guard until November 2026, and some file names, folders and settings still say so. Its name and version are `PRODUCT` in `frontend/src/sim/config/world.js`.

Freddie's fork is integrated with the current vehicle mounts, detailed models and air traffic, including camera haze and fixed-raid sensor comparisons. [Integration notes](docs/FREDDIE_FORK_INTEGRATION.md) record the source revisions, save compatibility and verification.

A counter-drone defence game and command-and-control simulator. You place systems modelled on real sensors and weapons around a site you choose, then watch a fusion node detect, track and engage inbound drones through a simulated [SAPIENT](docs/SAPIENT.md) (BSI Flex 335 v2.0) message network. On real map packs, an optional export and outbound test stream project simulated messages into the v2.0 format. This does not make the game a fully compliant live SAPIENT node.

![Wave 5 in progress: drones approach the site while the fusion node tracks them and tasks interceptors](docs/screenshots/wave.jpg)

## Contents

- [About this app](#about-this-app)
- [How this app works](#how-this-app-works)
- [Architecture and tech stack](#architecture-and-tech-stack)
- [How to run this app locally](#how-to-run-this-app-locally)
- [Documentation](#documentation)

## About this app

Bombadil puts you in charge of defending a site against small drones: first-person-view (FPV) strike drones, fibre-optic drones that emit no radio, fixed-wing strike drones, and the spotters that guide them. You have one fixed budget. Every radar, RF detector, camera, acoustic sensor, jammer, interceptor, missile, gun and laser costs money, and so does every shot. No single system handles every drone.

The heart of it is the gap between where drones really are and where your system believes they are. The fusion node is never told which drone a detection came from. It builds tracks from noisy, delayed and sometimes missing reports, so it can lag, merge two drones, or chase a ghost. A truth overlay shows both at once.

Every drone type, sensor, effector system and carrier has a Blender model in the 112-entry collection, alongside crewed aircraft and flying projectiles. Nearby equipment uses reduced copies, with simpler distant models and bounded soldier detail. The Airspace controls add civilian, grey-zone or wartime traffic; Off preserves the previous empty-airspace scenario. See [Model coverage](docs/MODEL_COVERAGE.md) for references and approximations, and [Live model integration](docs/LIVE_MODEL_INTEGRATION.md) for controls and limits.

The ten configurable carriers have two to four named equipment positions. Choose compatible sensors and effectors in the pack tray or patrol column; the game draws one vehicle with its actual fitted loadout. Large systems reserve nearby positions. [Vehicle mounting](docs/VEHICLE_MOUNTING.md) explains the capacities, public references and game assumptions.

It is built for three uses:

- **Learning:** what each kind of counter-drone system does well and badly, and how a SAPIENT network passes detections, tasks and alerts.
- **Planning exercises:** trying a laydown on generated ground or on real British and Estonian terrain, with lidar heights for woods and buildings, against a chosen mix of generic and real drones.
- **Questioning the numbers:** every figure carries its source and confidence, and can be edited.

The figures come from public sources, mostly vendor claims and press reports, and many are labelled assumptions. This is a game and a teaching tool, not a model to base real decisions on.

## How this app works

A run goes like this. The [user guide](docs/USER_GUIDE.md) covers each step in full.

1. **Choose a world.** Generated ground from a seed, or a real map of Great Britain or Estonia built from open data ([maps](docs/MAPS.md)).
2. **Mark what you defend.** A power station by default, or any area you draw, or a foot patrol on a route ([patrol mode](docs/PATROL_MODE.md)).
3. **Build a laydown.** Place generic or real systems from the toolbar, or deploy a unit's kit from a deployment pack. Each system's range ring follows the real ground around it ([sensors](docs/SENSORS.md), [effectors](docs/EFFECTORS.md), [vehicles](docs/VEHICLES.md)).
4. **Network it.** Every system is modelled as a SAPIENT node, linked to the fusion node by simulated Starlink or cellular. Links depend on the sky, the terrain, cell towers and your own jammers ([SAPIENT](docs/SAPIENT.md)).
5. **Check and rehearse.** Coverage maps show what the laydown sees of each drone, and the sandbox launches any attack without risk.
6. **Fight the waves.** The laydown locks. Drones fly in on routes and in formations; the fusion node associates detections into tracks, cues cameras, assigns weapons and asks for your approval if you set it to ([drones](docs/DRONES.md), [fusion and targeting](docs/FUSION_AND_TARGETING.md)).
7. **Review.** Pause and scrub back through the run, read the simulated SAPIENT messages with plain-English notes, count casualties among simulated people ([people](docs/PEOPLE.md)), and compare what you spent with what the attack cost.

Underneath, a deterministic simulation moves in fixed steps of 0.05 game seconds. Detection, propagation, jamming, hit chance and blast are physical models with published or labelled figures ([physics and propagation](docs/PHYSICS_AND_PROPAGATION.md)). The same seeds and laydown always give the same run, which is what makes replays and saved runs exact.

| | |
|---|---|
| ![Systems placed around the site, with ranges drawn over the terrain](docs/screenshots/laydown.jpg) | ![The Messages tab with a plain-English note on each field](docs/screenshots/messages.jpg) |
| ![Sensor coverage for a low, RF-silent drone](docs/screenshots/coverage.jpg) | ![A paused replay with the timeline and its event markers](docs/screenshots/replay.jpg) |

## Architecture and tech stack

The simulation runs in the browser, and the backend only stores and serves: it takes no part in live play, so a game keeps playing if the backend stops ([ADR 0001](docs/adr/0001-simulation-runs-in-the-browser.md)). Signing in is the exception ([ADR 0004](docs/adr/0004-local-accounts-with-recovery-codes.md)). Real map packs are built by a separate Python tool that the backend starts on request.

```mermaid
flowchart LR
  subgraph browser["Browser"]
    ui["ui/<br/>React panels"]
    game["game.js<br/>wiring and frame loop"]
    sim["sim/<br/>rules, SAPIENT network, tracker"]
    render["render/<br/>three.js view"]
    api["api/<br/>client, pack store, run saver"]
  end
  subgraph local["FastAPI on 127.0.0.1:8200"]
    routes["routes/"] --> services["services/"] --> db[("SQLite")]
  end
  builder["tools/mapbuild<br/>map pack builder"]
  maps[("~/site-guard-maps")]
  ui -- commands --> game -- "commands, step" --> sim
  sim -- state --> render
  sim -- state --> ui
  api -- "JSON /api/v1" --> routes
  services -- "starts a build" --> builder --> maps
  services -- "lists and serves packs" --> maps
```

Three rules hold it together: the simulation has no DOM and no rendering, so a whole game runs in Node for tests; the view and panels only read simulation state, and every change goes through logged commands; and the simulation moves in fixed steps, so results never depend on frame rate. The full picture is in [ARCHITECTURE.md](docs/ARCHITECTURE.md), and the HTTP API in [API.md](docs/API.md).

| Layer | Technology | What it does here |
|---|---|---|
| Simulation | JavaScript (ES modules), no runtime dependencies | Rules, sensor and propagation models, Kalman filter tracking, SAPIENT messages. Runs in the browser or in Node |
| 3D view | [three.js](https://threejs.org) 0.187 | Terrain, systems, drones, tracks and range rings |
| Interface | [React](https://react.dev) 19, [Leaflet](https://leafletjs.com) 1.9 | Panels, the SAPIENT dock and the start screen's map |
| Build | [Vite](https://vite.dev) 8 | Development server and production bundle |
| Backend | Python 3.12+, [FastAPI](https://fastapi.tiangolo.com), Pydantic, Uvicorn | Accounts, saved data, map pack listing and builds, and serving the built game |
| Database | SQLite through Python's `sqlite3` | One local file with JSON columns ([ADR 0002](docs/adr/0002-sqlite-with-json-columns.md)) |
| Map builder | Python 3.12+, NumPy, rasterio, pyproj, Shapely, pyogrio | Turns open height, lidar, map and satellite data into `.sgmap` packs |
| Tests | [Vitest](https://vitest.dev), Testing Library, jsdom, pytest, pytest-cov | Simulation, UI, API and builder tests, plus reference runs that pin down behaviour |
| Tooling | npm, [uv](https://docs.astral.sh/uv/) | Pinned dependencies with lockfiles |

## How to run this app locally

You need [Node.js](https://nodejs.org) 22.22.2 or later on the 22 line, 24.15 or later on the 24 line, or 26 and later, and [uv](https://docs.astral.sh/uv/), which installs a suitable Python by itself. From the project folder:

```bash
npm --prefix frontend ci
```

```bash
npm --prefix frontend run build
```

```bash
uv --directory backend run --no-dev python -m app
```

Then open <http://localhost:8200> and press **Create account**. The first two commands are only needed once, or again after changing the frontend. The app runs entirely on your machine and, unless you choose otherwise, is reachable only from this computer. To play from a phone or another computer on your own Tailscale network, see [DEVELOPING.md](docs/DEVELOPING.md#running-it) and read [SECURITY_NOTES.md](docs/SECURITY_NOTES.md) first. It works offline, apart from the live map styles, which you can turn off.

To work on the code, run the backend as above and the Vite development server in a second terminal; the game is then at <http://localhost:5199> and reloads as you edit:

```bash
npm --prefix frontend run dev
```

Real maps are optional. Packs you build are kept in `~/site-guard-maps`, and packs you import are kept in the browser. Building one downloads open data, often several GB the first time in an area, so check the sizes in [MAPS.md](docs/MAPS.md) first. Saved data lives in `backend/data/siteguard.db`. Tests, reference runs and conventions are in [DEVELOPING.md](docs/DEVELOPING.md).

## Documentation

**Using it**

| Document | What it covers |
|---|---|
| [User guide](docs/USER_GUIDE.md) | Every step of a run, deployment packs, people, patrols and keys |
| [Maps](docs/MAPS.md) | Map types, real maps and generated ground, building and installing packs, grids, data sources, privacy |
| [Patrol mode](docs/PATROL_MODE.md) | Defending soldiers on the move instead of a site |
| [Glossary](docs/GLOSSARY.md) | Terms and abbreviations |

**The models and the inventory**

| Document | What it covers |
|---|---|
| [Physics and propagation](docs/PHYSICS_AND_PROPAGATION.md) | Radar, RF, optical and acoustic detection, terrain and line of sight, jamming, weather, flight, hit chance, blast |
| [Drones](docs/DRONES.md) | Every threat drone, its figures, behaviour, waves and sources |
| [Sensors](docs/SENSORS.md) | Every sensor, generic and real, with figures and sources |
| [Effectors](docs/EFFECTORS.md) | Jammers, interceptors, missiles, guns and lasers, with magazines and costs |
| [Vehicles](docs/VEHICLES.md) | Vehicles, mounts, masts, crews and mobility |
| [People](docs/PEOPLE.md) | Simulated people, crews, protection and casualties |
| [Paint sources](docs/PAINT_SOURCES.md) | Where each 3D model's colours come from |

**The network and the fusion engine**

| Document | What it covers |
|---|---|
| [SAPIENT](docs/SAPIENT.md) | The BSI Flex 335 messages, nodes, tasking and how closely the game follows the standard |
| [Fusion and targeting](docs/FUSION_AND_TARGETING.md) | Tracking, classification, threat evaluation, automatic weapon assignment, and measured results |

**Engineering**

| Document | What it covers |
|---|---|
| [Architecture](docs/ARCHITECTURE.md) | Layers, the frame loop, determinism, replay, persistence, the backend and the builder |
| [API](docs/API.md) | Every backend route, its limits and errors |
| [Developing](docs/DEVELOPING.md) | Setup, the three test suites, reference digests, conventions, adding systems and drones |
| [Apache asset study](docs/APACHE_ASSET_STUDY.md) | Blender source, interactive helicopter preview, export workflow and visual reference comparison |
| [Orlan and Shahed studies](docs/DRONE_ASSET_STUDIES.md) | Photographic research, editable drone models, exports and interactive inspection |
| [Russian drone collection](docs/RUSSIAN_DRONE_ASSETS.md) | The complete Russian-origin roster, photographed variants, Blender sources and inspection links |
| [Chinese and COTS drone collection](docs/CHINA_COTS_ASSETS.md) | All seven Chinese and thirteen commercial entries, original Blender models, reference research and scale notes |
| [Iranian drones and vehicles](docs/IRANIAN_DRONES_AND_VEHICLES.md) | Complete Iranian roster, three carrier vehicles and four complete vehicle-mounted systems |
| [Additional mounted systems](docs/MOUNTED_SYSTEM_ASSETS.md) | Default mounted configurations, carrier provenance and complete exterior assemblies |
| [Additional vehicle models](docs/ADDITIONAL_VEHICLE_ASSETS.md) | Boxer, MAN SV, Wolf, Jackal, Foxhound, Transit and DAF LF exterior studies |
| [Crewed aircraft models](docs/CREWED_AIRCRAFT_ASSETS.md) | Dauphin, Chinook, Merlin, A400M, Typhoon and 747-8 exterior studies |
| [Missiles and interceptor models](docs/PROJECTILE_ASSETS_AND_SPEEDS.md) | Ten projectile assets, public speed evidence, simulation changes and limitations |
| [Detailed soldier prototype](docs/SOLDIER_RENDERING_PROTOTYPE.md) | Regular and manpack figures, bounded rendering and performance evidence |
| [Live model integration](docs/LIVE_MODEL_INTEGRATION.md) | Detailed models in the game, performance budgets, carriers, projectiles and replay |
| [Complete model coverage](docs/MODEL_COVERAGE.md) | All 112 models, remaining sensor/effector studies, comparable-product references and editable-source checks |
| [Air traffic](docs/AIR_TRAFFIC_PLAN.md) | Civilian, grey-zone and wartime profiles, route scheduling and remaining limits |
| [Decision records](docs/adr/) | Why the simulation runs in the browser, SQLite with JSON, the terrain path model, local accounts |

**Assurance**

| Document | What it covers |
|---|---|
| [Secure by Design](docs/SECURE_BY_DESIGN.md) | How the app follows Secure by Design principles, with evidence and gaps |
| [Security notes](docs/SECURITY_NOTES.md) | The detailed register of security decisions and accepted risks |
| [Accessibility](docs/ACCESSIBILITY.md) | Where the app stands against WCAG 2.2 AA, and what is missing |

**Project history**

| Document | What it covers |
|---|---|
| [Development story](docs/DEVELOPMENT_STORY.md) | How the app was built, in order |
| [Implementation plan](docs/MASTER_IMPLEMENTATION_PLAN.md) | The plan and its progress |
| [Real mapping plan](docs/REAL_MAPPING_PLAN.md) | How real maps were planned and measured |
| [To do](docs/TODO.md) | Known work still open |

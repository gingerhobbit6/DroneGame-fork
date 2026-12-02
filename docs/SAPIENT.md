# SAPIENT

What SAPIENT is, how a SAPIENT system works, and how this game models its messages. Every simulated sensor and weapon, along with the fusion node, exchanges SAPIENT-shaped messages inside the game. This page describes that simulation and its current limits. How the fusion node turns the messages into tracks and decisions is in [FUSION_AND_TARGETING.md](FUSION_AND_TARGETING.md).

## What SAPIENT is

SAPIENT (Sensing for Asset Protection using Integrated Electronic Networked Technology) is an open standard and open architecture for networking sensors and effectors from different makers. The UK Ministry of Defence developed it through Dstl, and the British Standards Institution publishes it as **BSI Flex 335**, the interface control document (ICD). The game models parts of **BSI Flex 335 version 2.0**; it does not yet implement a compliant live interface.

The idea behind it, as Dstl's summary puts it, rests on four principles:

1. **Autonomy at the edge.** Each sensor processes its own data.
2. **Information, not raw data.** A sensor sends what it found (a detection with its uncertainty), not its video or radar returns, which keeps network traffic low.
3. **Fusion and tasking at the centre.** A fusion node combines everyone's information and decides what each node should do next.
4. **Autonomous execution.** A node carries out a task it receives by itself.

Because every node speaks the same interface whatever kind of sensor or weapon it is, a fusion node can take a radar from one maker and a camera from another without bespoke integration. The standard says what is exchanged, not how a node works inside.

### History and status

| | |
|---|---|
| Origins | Dstl's SAPIENT ICD went through several versions; version 7 replaced XML messages with Protocol Buffers (protobuf) |
| BSI Flex 335 v1.0 | Came into effect on 31 May 2023, sponsored by the MOD, with an industry advisory group |
| BSI Flex 335 v2.0 | Published in 2024, and the version assessed here. Both BSI versions cover effectors (jammers, kinetic systems, lasers and RF weapons) as well as sensors |
| Defence adoption | The MOD has adopted SAPIENT as its standard for counter-uncrewed aircraft systems (counter-UAS) |
| NATO | Evaluated in NATO's counter-UAS Technical Interoperability Exercises (TIE); NATO is adopting it as the basis of a standardisation recommendation (STANREC) for counter-UAS |
| In use | Used to help protect the 2025 NATO summit in The Hague |
| Governance | BSI publishes new versions. Dstl runs the SAPIENT Standardisation Committee (S3C), open to industry |

The ICD is free to download from BSI. Dstl publishes the protobuf message definitions ([dstl/SAPIENT-Proto-Files](https://github.com/dstl/SAPIENT-Proto-Files)), an open-source test harness that checks a component's messages against version 2 ([dstl/BSI-Flex-335-v2-Test-Harness](https://github.com/dstl/BSI-Flex-335-v2-Test-Harness), Apache 2.0) and optional middleware for routing and logging messages.

## How a SAPIENT system works

```mermaid
flowchart LR
  subgraph edge["Edge nodes"]
    radar["Radar"]
    cam["Camera"]
    rf["RF detector"]
    eff["Effector<br/>(jammer, gun, interceptor)"]
  end
  mw["Middleware<br/>(routes, validates, logs)"]
  fusion["Fusion node"]
  c2["C2 operator screen"]
  radar -- "registration, status,<br/>detections" --> mw
  cam --> mw
  rf --> mw
  eff -- "status, task acks" --> mw
  mw <--> fusion
  fusion -- "tasks" --> mw
  mw -- "tasks" --> cam
  mw --> eff
  fusion -- "fused tracks, alerts" --> c2
  c2 -- "alert acks" --> fusion
```

**Roles.**

- **Edge nodes** are the sensors and effectors. Comments in the message definitions still call a node an ASM (autonomous sensor module), the name from earlier versions.
- **The fusion node** combines detections into tracks, works out what they are, and tasks the edge nodes. Earlier versions and Dstl's tools call this role the DMM (decision-making module). Fusion nodes can be layered, a child reporting its coverage to a parent.
- **Middleware** passes messages between nodes, checks them and logs them. It answers a message that breaks the rules with an Error.
- **The C2 operator screen** shows the picture and lets a person respond to alerts.

**A node's life on the network.**

1. **It registers.** It sends a Registration describing itself: its node type (radar, camera, jammer, kinetic, laser and so on), its modes, what it reports and in what form, and the commands it accepts. The fusion node answers with a RegistrationAck.
2. **It keeps in touch.** It sends a StatusReport at the interval it declared: its mode, health, position, power, current task, and conditions such as weather or clutter. When it leaves, it says goodbye in a final status report.
3. **It reports.** A sensor sends a DetectionReport for each thing it detects: where (as range and bearing from itself, or as a position), how sure it is, what it thinks it is (a classification tree), its velocity and any radio signal it heard. Each node numbers the objects it sees itself (`object_id`).
4. **It is tasked.** The fusion node sends a Task: point at a place (`look_at`), change mode (`mode_change`), change sensitivity or reporting rate, move, patrol or follow, or a free-text `request`. The node answers with a TaskAck: accepted, rejected with reasons, and later completed or failed.
5. **People are told.** Alerts carry anything an operator should know or decide; an AlertAck carries the answer.

**On the wire.** Every message is a protobuf `SapientMessage`: the UTC time of its content, the sender's node id, an optional destination id, and exactly one content message. Node ids are UUIDs; reports, objects, tasks and alerts are identified by ULIDs, which sort by time. Dstl's test harness sends each message over TCP as binary protobuf, preceded by its length as a 4-byte little-endian integer.

**What the standard leaves open.** It does not define how a node detects or fuses, nor does it have a dedicated message for permission to fire or confirming a kill. It does define a core object classification taxonomy, a behaviour taxonomy, and how extensions are declared. Capabilities and some task requests use descriptive text.

## How the game uses SAPIENT

The game simulates SAPIENT message exchange inside one browser process. Its game logic does not depend on a live SAPIENT connection. Messages are JavaScript objects using field names and enum names from the official proto3 definitions, with RFC 3339 timestamps. Many are structurally parseable as protobuf JSON, but that does not establish semantic, lifecycle or wire-protocol conformance. A separate, opt-in v2.0 projection and outbound test stream are described under [Interoperability](#interoperability). The [v2.0 requirements matrix](SAPIENT_V2_REQUIREMENTS.md) assesses the original game bus separately.

**What is simulated.**

- **Nodes.** Every placed system is a node with its own UUID, plus three fixed nodes: the fusion node, the C2 operator screen and the site's perimeter sensor. Sensors and effectors register with the fusion node; the fusion node registers with the operator screen.
- **Middleware.** Every message passes a lightweight validator ([`sapient.js`](../frontend/src/sim/sapient.js)) that checks the envelope, ids and selected mandatory fields. It records an Error for a message that fails those checks. This is not the standard's complete field and semantic validation.
- **The network itself.** Each message is carried by Starlink or cellular, with delay, queueing and loss that depend on the sky, terrain, cell towers and your own jammers ([`comms.js`](../frontend/src/sim/comms.js)). A task only takes effect when it arrives, and a node whose status reports stop getting through is reported as lost contact.
- **Time and ids.** Timestamps follow simulated time from 2026-01-01T00:00:00Z, so a paused or fast-forwarded run stays consistent. Ids come from the seeded random stream, so a replayed run produces the same ids.

### Code

| File | What it does |
|---|---|
| [`sim/sapient.js`](../frontend/src/sim/sapient.js) | The message envelope, ULID and UUID generators, locations, the validator, and the message bus |
| [`sim/network/registration.js`](../frontend/src/sim/network/registration.js) | Registration, status reports, leaving the network, and lost-contact alerts |
| [`sim/network/sensors.js`](../frontend/src/sim/network/sensors.js) | Sensor detection reports |
| [`sim/network/fusion.js`](../frontend/src/sim/network/fusion.js) | Fused detection reports to the operator screen, track and kill alerts |
| [`sim/network/tasking.js`](../frontend/src/sim/network/tasking.js), [`cameras.js`](../frontend/src/sim/network/cameras.js) | Tasks to effectors, jammers and cameras, and their acknowledgements |
| [`sim/network/authority.js`](../frontend/src/sim/network/authority.js) | Alerts, and operator approval of engagements |
| [`sim/comms.js`](../frontend/src/sim/comms.js) | Delay and loss over Starlink or cellular |
| [`sapient-v2/project.js`](../frontend/src/sapient-v2/project.js), [`taxonomy.js`](../frontend/src/sapient-v2/taxonomy.js) | Copies game messages into an optional v2.0 projection, maps supported taxonomy and rejects unsupported export cases |
| [`ui/sapient-v2-stream.js`](../frontend/src/ui/sapient-v2-stream.js), [`backend/app/routes/sapient_bridge.py`](../backend/app/routes/sapient_bridge.py) | Opt-in outbound test stream over a same-origin WebSocket and backend TCP bridge |
| [`ui/dock/`](../frontend/src/ui/dock/) | The Nodes, Messages and Network tabs |
| [`ui/sapient-help.js`](../frontend/src/ui/sapient-help.js) | Plain-English notes for each field, used by Explain |

### Nodes

| Systems | `node_type` |
|---|---|
| Radars | `NODE_TYPE_RADAR` |
| EO/IR cameras | `NODE_TYPE_CAMERA` |
| RF detectors | `NODE_TYPE_PASSIVE_RF` |
| Acoustic sensors | `NODE_TYPE_ACOUSTIC` |
| Perimeter sensor | `NODE_TYPE_PROXIMITY_SENSOR` |
| RF and GNSS jammers | `NODE_TYPE_JAMMER` |
| Guns, missiles, interceptor drones | `NODE_TYPE_KINETIC` |
| Lasers | `NODE_TYPE_LDEW` |
| RF directed-energy weapon | `NODE_TYPE_RFDEW` |
| Fusion node | `NODE_TYPE_FUSION_NODE` |

Crewed systems worked by hand ([EFFECTORS.md](EFFECTORS.md#crewed-systems-off-the-network)) still register, but they cannot be wired, are never tasked and are never reported as lost. Each registration declares, for each mode, the commands the node accepts:

| Node | Commands declared | Used for |
|---|---|---|
| Camera | `COMMAND_TYPE_LOOK_AT`, `COMMAND_TYPE_MODE_CHANGE` (Search, Track) | Cueing it onto a track, and sending it back to its search sweep |
| Jammer | `COMMAND_TYPE_MODE_CHANGE` (Standby, Jam) | Switching it on and off |
| Other effectors | `COMMAND_TYPE_REQUEST` (Engage) | Engaging a track; `command_parameter` carries the track's `object_id` |
| Other sensors, fusion node | none | They are never tasked |

### Message flow

| Message | From → to | When |
|---|---|---|
| Registration, RegistrationAck | node → fusion node, and back | A system is built (the fusion node: at the start of a run) |
| StatusReport | node → fusion node | Every 5 s, and at once on a change of mode or task. Sensors include light, weather and clutter as `status` entries. `SYSTEM_GOODBYE` when a system is removed |
| DetectionReport | sensor → fusion node | Each scan that finds something, in range and bearing from the sensor. Bearing-only sensors leave out range |
| DetectionReport | fusion node → operator screen | Every second for each track past tentative, as a position, with `derived_detection` naming the sensor reports it was built from |
| Task, TaskAck | fusion node → node, and back | Engaging, re-tasking and stopping effectors; switching jammers; pointing cameras |
| Alert, AlertAck | fusion node → operator screen, and back | New tracks, warning and critical zones, loitering, lost and restored contact, kills, engagement requests |
| Error | middleware → sender | A message that fails validation |

### Seeing it in the game

The **SAPIENT** panel shows the network as it runs ([USER_GUIDE.md](USER_GUIDE.md)):

- **Nodes:** every node with its SAPIENT type, mode, task and message counts.
- **Messages:** retained messages, filterable by type and node. **Explain** adds a plain-English note beside each field, **Inject fault** sends a malformed report to show the middleware's Error, and **Export** saves the original retained log as newline-delimited JSON. **Export v2** downloads a separate projected log; **V2 report** then downloads its conversion report. **Start v2 stream** begins optional outbound test/replay output.
- **Network:** each node's Starlink or cellular link and the packets on it.

## Where the game departs from the standard

These include game conventions and current conformance gaps.

- **Engaging.** SAPIENT has no engage command. The fusion node sends a Task with `request: "Engage"` and the track in `command_parameter`, which effectors declare in their registration.
- **Weapon release.** SAPIENT has no message for asking permission to fire. When engagement authority requires it, the fusion node sends an Alert to the operator screen, and the operator's answer comes back as an AlertAck: accepted, rejected, or cancelled if it lapses.
- **Kill confirmation.** There is no message for it. The effector completes its task, the fusion node raises an Alert, and confirms only once the sensors have lost the track.
- **Taxonomy.** Classification and behaviour are not wholly free text in v2.0. The internal game messages use unqualified class names such as `Air Vehicle` and `UAV`, and sometimes the deprecated `Unknown`. V2.0 requires namespaced core classes or declared extensions. `Approaching` and `Departing` are not in its behaviour taxonomy; `Loitering` is. These values make otherwise parseable internal detections semantically non-conformant; the optional projection maps supported values separately.
- **Regions.** The standard requires every mode to declare a region definition, so each declares an area of interest, but no node acts on region tasks and the fusion node never sends them.
- **Two shortcuts outside the network.** The fusion node reads an effector's magazine directly rather than from its status, and a slewing jammer turns to its target without a task of its own. Both are marked `shortcut:` in `tasking.js`.
- **Height on generated ground.** On a real map, `z` is height above the WGS84 ellipsoid, as `LOCATION_DATUM_WGS84_E` says. On generated ground there is no real geodesy, so `z` is height above the station base and latitude and longitude are placed around a fictional origin ([MAPS.md](MAPS.md)).
- **Bearings.** On generated ground bearings are from true north (`RANGE_BEARING_DATUM_TRUE`). On a real map the scene is aligned to the national grid, so they are from grid north (`RANGE_BEARING_DATUM_GRID`).

## What has been checked

In November 2026 a run with one of each common system type (radars, RF detectors, cameras, jammers, interceptors, a missile and lasers) was played for two waves without a browser. All 10,040 messages were then parsed strictly against the official v2.0 `.proto` files with Python `protobuf`, rejecting unknown fields, and checked against selected protobuf field options (`is_mandatory`, `is_ulid`, `is_uuid`, mandatory `oneof`s).

- Every message parsed: its field names and enum values were recognised by that version of the protobuf definitions.
- 10,039 passed those structural and field-option checks. The one that did not was the deliberate fault from **Inject fault**. This result did not check all normative BSI Flex 335 rules, including taxonomy values and the live connection lifecycle.
- Before this check every registration failed at least one rule (missing `settle_time`, task definitions and `sub_class` levels, and declared no commands), and the RF directed-energy weapon was typed as a laser. Those were fixed.

The in-game validator checks the envelope, ids and selected mandatory fields of each message type, including parts of each registration's modes. It is lighter than a full check against the `.proto` files and BSI Flex 335. [`sapient-registration.test.js`](../frontend/tests/sapient-registration.test.js) registers every system in the catalogue and requires that validator to accept each one. There is no claim of full SAPIENT compliance.

A complete one-wave fixture produced 2,798 internal messages. The deliberately malformed detection and its synthetic error accounted for both exclusions. All 2,796 exported messages parsed with Dstl's protobufs, and all 13 nodes completed the startup sequence in the local checker. Dstl's v5.2.4 message validator rejected all 13 registrations because they contain explicit zero durations. It accepted the other 2,783 messages. The V2 report identifies each affected registration and field. A full peer session with the Dstl harness remains untested. [Implementation evidence and reproduction commands](SAPIENT_V2_IMPLEMENTATION.md)

A separate recorder-availability fixture has one accepted replay registration. It measured 500 ms of simulated time from an empty recorder to the first frame the replay viewer could use. Dstl accepted the registration and all four statuses before and after the backend replay transformation. [Recorder evidence](SAPIENT_V2_IMPLEMENTATION.md#accepted-recorder-registration)

## Interoperability

Normal play still uses the browser's internal message bus. The optional output path copies messages from that bus and cannot change simulation decisions, task delivery, scores or replay digests.

**Exports.** **Export** saves the retained game log as newline-delimited JSON. **Export v2** makes a separate protobuf JSON projection, and **V2 report** downloads the counts, exclusions and mapping warnings from that export. The projection maps supported core classes and behaviours without changing the game messages. It rejects generated ground because its fictional coordinates cannot truthfully be labelled WGS84, and it excludes the game's `Error`, whose `packet` is base64 JSON rather than the original protobuf bytes. Both exports use only the newest 5,000 retained messages; registrations may have rolled out of a long run. A v2 export is a test artefact, not a complete traffic capture or proof of full conformance.

**Outbound test stream.** An operator can set `SAPIENT_V2_HOST` and `SAPIENT_V2_PORT` on the backend to choose one TCP destination. When neither is set, the bridge is disabled; both are required to enable it. On a real map pack, a signed-in user can press **Start v2 stream** in the Messages tab. The browser sends a projected registration and latest status for retained active edge nodes, then forwards new edge-node registration, status and detection messages over a same-origin WebSocket. The backend validates selected protobuf fields, opens a separate TCP session for each edge node, waits for `RegistrationAck`, and sends binary protobuf with the required four-byte little-endian length prefix. It reads peer messages and attempts reconnects, but does not execute external tasks or feed external detections into the game; a peer task stops that node's stream. Fusion-node output and the game's internal task, acknowledgement and alert traffic are outside this browser stream.

The wire registration identifies the source as a simulation replay and declares zero task capacity in each mode. The bridge strips command declarations and active-task references before transmission. Observation timestamps follow simulated time. The game export retains the simulation's internal capability declarations. Full node conformance remains unproven. [Conformance plan](SAPIENT_CONFORMANCE_PLAN.md) · [Requirements matrix](SAPIENT_V2_REQUIREMENTS.md) · [Bridge security boundary](security/SAPIENT_V2_BOUNDARY.md)

SAPIENT itself specifies no authentication or encryption. The app checks the browser's session and same-origin WebSocket access, while the selected TCP leg remains an unauthenticated protocol connection. Use a local or closed test network and treat peer messages as untrusted.

## Further reading

- [GOV.UK: SAPIENT autonomous sensor system](https://www.gov.uk/guidance/sapient-autonomous-sensor-system): what it is, adoption, and where to get the ICD and tools.
- [GOV.UK: BSI publishes updated SAPIENT standard](https://www.gov.uk/government/news/new-milestone-as-bsi-publishes-updated-sapient-standard): the version 2.0 announcement.
- [dstl/SAPIENT-Proto-Files](https://github.com/dstl/SAPIENT-Proto-Files): the official message definitions used to check the game's simulated message structure.
- [dstl/BSI-Flex-335-v2-Test-Harness](https://github.com/dstl/BSI-Flex-335-v2-Test-Harness): Dstl's compliance test harness.
- [GLOSSARY.md](GLOSSARY.md): node, fusion node, ICD and other terms.

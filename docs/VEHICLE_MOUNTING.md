# Vehicle mounting positions

Version 0.23.0 introduces named mounting positions shared by the deployment UI,
simulation, saved laydowns and live/replay rendering. The layout is a conservative
game assumption based on the selected vehicles' visible configuration. No maker
publishes a universal number of independent counter-drone sensors and effectors
that can be fitted to these vehicles.

## Capacity decisions

The main position accepts one compatible sensor or effector. Auxiliary positions
accept compact sensors. Jackal additionally has a restricted GPMG position.
The alternatives in this table are not additive maxima.

| Carrier | Total positions | Ordinary maximum sensor/effector mix |
| --- | ---: | --- |
| Patria 6×6 | 3 | 3 sensors, or 2 sensors + 1 effector |
| Boxer | 4 | 4 sensors, or 3 sensors + 1 effector |
| MAN SV HX60 | 4 | 4 sensors, or 3 sensors + 1 effector |
| DAF LF box lorry | 4 | 4 sensors, or 3 sensors + 1 eligible effector |
| Toyota Hilux | 3 | 3 sensors, or 2 sensors + 1 effector |
| Land Rover Wolf pickup | 2 | 2 sensors, or 1 sensor + 1 effector |
| Jackal 2 | 3 | 2 sensors + 1 light effector, or 1 sensor + 2 effectors |
| Foxhound | 3 | 3 sensors, or 2 sensors + 1 effector |
| Ford Transit | 3 | 3 sensors, or 2 sensors + 1 eligible effector |
| Mule, THeMIS class | 2 | 2 sensors, or 1 sensor + 1 effector |

Compact positions accept RF-360, Wingman, the small Boson camera housing, NW0
and a single EchoGuard panel. Large radomes, long-lens directors and paired
acoustic dishes require the main position. Compact positions cannot grow into
multi-panel radar arrays. Slot heights are bounded independently of the taller
inspection stands and fixed-site mast options.

Large primary equipment reserves adjacent positions. Skyranger and Paladin
occupy the main installation area, leaving the reserved auxiliary positions
unavailable. Other bulky installations have narrower reservations. The
reservation belongs to an installation in the main position; a compact sensor
in an auxiliary position does not inherit a main array's restrictions. The
authoritative per-vehicle choices and reservations are in
`shared/vehicle-mounts.json`; the UI must explain a blocked combination rather
than silently omit its equipment.

Transit and DAF represent surveillance conversions. They accept suitable
sensors, jammers and compact interceptor assemblies, with no gun or missile
launcher. The DAF's inherited Giraffe option remains a representative reinforced
conversion; it is not claimed to fit an ordinary commercial box body. None of
these positions certifies roof strength, power provision, cable routing, recoil
loads or a real installation. Vehicle payload is not a roof-mount allowance.
Complete dedicated systems such as Gepard keep their fixed authored assembly,
without invented spare mounting positions.

## Public references and interpretation

Sources checked on 16 November 2026:

| Carrier | Evidence used |
| --- | --- |
| Patria | [Manufacturer](https://www.patriagroup.com/products-and-services/protected-mobility/wheeled-mobility/patria-6x6) and [brochure](https://www.patriagroup.com/download/patria-6x6-brochure-2). A major combat-support installation with restrained peripheral equipment, not multiple interchangeable turrets. |
| Boxer | [ARTEC turret interface](https://www.artec-boxer.com/vehicles/infantry-fighting-vehicle/fit-for-options/) and [APC sheet](https://www.artec-boxer.com/fileadmin/documents/BOXER_APC.pdf). A prepared mission module plus small situational-awareness and countermeasure fittings. |
| MAN | [MOD vehicle brochure](https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/1091383/DESA_sales_brochure.pdf), page 17, and [Army logistics vehicles](https://www.army.mod.uk/learn-and-explore/equipment/logistic-vehicles/). The larger cargo platform supports the game's main assembly and separated small sensor positions. |
| DAF | [DAF LF description](https://www.daf.com/en/news%20and%20media/news%20articles/global/2017/q3/29%2008%202017%20the%20new%20daf%20lf%20pure%20excellence/) and [bodybuilder guidance](https://www.dafbbi.com/-/media/files/bbi/euro-3-5/bodybuilder-guidelines/en/bbg201222en.pdf?h=235&hash=CF8BFF78A9269B27800B65DAAD82019C&rev=348d30f2908749c09994bc95f8e00ff1&w=200). Body specifications depend on the conversion; cab ratings do not certify its box roof. |
| Hilux | [Toyota launch pack](https://media.toyota.co.uk/wp-content/uploads/sites/5/pdf/8th-gen-Hilux-launch-pack.pdf) and [selected-generation photographs](https://media.toyota.co.uk/images/hilux-invincible-exterior-static-2016-2019/). The short double-cab bed and wheel boxes favour one central assembly with separate small brackets. |
| Wolf | [The selected single-cab bikini pickup](https://www.mod-sales.com/stock/land-rover-tum-wolf-110-single-cab-bikini-pickup-rhd-1). Its canvas cab is not treated as a rigid equipment roof. The game's asset is not the two-weapon RWMIK configuration. |
| Jackal | [British Army Jackal 2](https://www.army.mod.uk/learn-and-explore/equipment/reconnaissance-vehicles/jackal-2/). The documented GPMG and separate main weapon justify the restricted second effector position. |
| Foxhound | [GDLS description](https://uk.gdls.com/foxhound/) and [Army page](https://www.army.mod.uk/learn-and-explore/equipment/protected-patrol-vehicles/foxhound/). Modular mission roles support one main position, without assuming every advertised fit can coexist. |
| Transit | [Ford manual](https://www.fordservicecontent.com/Ford_Content/Catalog/owner_information/CG3796en-202311-20231212105727.pdf), printed page 353. The high-roof rack allowance is distinct from the unsupported roof panel. The game therefore treats fittings as a conversion, not bare-roof attachments. |
| Mule | [Milrem THeMIS family](https://milremrobotics.com/themis-family/) and [configuration announcement](https://milremrobotics.com/milrem-robotics-to-supply-worlds-largest-combat-ugv-order-to-the-uae-ministry-of-defence/). The central modular payload and combined radar/camera Observe configuration support one main payload and a compact sensor. Generation-dependent payload claims do not determine slot counts. |

## State and rendering contract

Each device remains an independent structure with its own sensing, networking,
ammunition, aiming and damage. Mounted structures share a `carrierId` and each
has a `mountSlot`, alongside `vehicle`. Slot coordinates come from the trusted
catalogue, never arbitrary coordinates in a save. The simulation uses the slot's
sensor height; drawing a low roof sensor does not retain a fictitious 15 m mast.

A carrier consumes one inventory item regardless of fitted device count. Each
device consumes its own item, including duplicate devices of the same type.
Placement and refits must validate the complete selection before changing the
deployment. Whole-vehicle removal refunds its devices; explicit module removal
targets the selected node. The hull remains while any fitted device survives.
There is no new shared vehicle-health model: damage continues to affect the
targeted device, an explicit simulation simplification.

Legacy one-system patrol rows and independent parked vehicles remain readable.
Old vehicles at identical coordinates must not be merged. New patrol rows carry
`mounts: [{slot, system, settings?}]`. Saved structures retain carrier and slot
identity, and replay reconstructs ownership from recorded state rather than the
surviving live scene.

The renderer elects one hull owner and fits each occupied slot independently.
Equipment retains metre scale, independent aim and emission points. Detailed
and fallback paths must agree on occupancy and positions. Integrated components
already present on a complete turret do not create additional free sensor nodes.
Named compact supports use a representative 50 mm diameter; main supports use
120 mm. The heights and deck contact points come from each slot's geometry.
Jupiter and Sensofusion need explicit detachable payload groups in their compact
exports because their previous material batching joined the device and hull.

## Verification

Evidence is under `output/mounting`:

- Actual runtime meshes were checked at all 31 named positions. Swept-footprint
  checks identified 65 conflicting primary/auxiliary pairs and added the required
  reservations; no permitted tested combination retains a conflict. The tests
  also cover translated/rotated carriers, physical support bounds at 1× and 4×,
  equipment contact, emission points and mast-view positioning.
- The running game displayed all ten fully fitted carrier profiles, each with
  one hull and all selected equipment. UI checks placed a three-device Hilux,
  refitted its rear sensor, removed two individual devices, and retained the hull
  with the surviving device. Replay restored the original three-device fit and
  historical position with stable paused poses; disabling detail kept one
  procedural carrier.
- The patrol interface changed individual positions, then the saved loadout
  round-tripped unchanged. All three devices moved together and the detailed
  scene retained one hull and three equipment models.
- All 438 backend tests passed with 96.90% branch-enabled coverage. Boundary
  checks include carrier identity, slot compatibility, duplicate positions,
  panel limits and the combined parked/patrol device limit. Code and security
  review covered atomic stock/cost validation and trusted rendering inputs.
  No formal security scan or new dependency was introduced.
- The final broad frontend run completed 3,027 passing tests and one failure
  against the earlier height-label formatting. It began before that final
  display-only correction. A fresh run of all three affected UI suites passed
  53 tests, including entering the displayed minimum. Across the latest suite
  runs, all 124 suites and 3,028 distinct tests pass. Frontend coverage was not
  measured. No thresholds were lowered.
- The production build passed, with the existing large-chunk warning. All 112
  built runtime GLBs match their source copies. A deployment through the built
  UI loaded the carrier and all three equipment models under unchanged normal
  security headers, without page errors, console errors or CSP violations.
  Account/storage API fixtures prevented writes to the user's database and were
  removed after testing.

The current runtime pack is 76,824,796 bytes. Only Jupiter and Sensofusion's
compact derivatives changed to preserve detachable payload groups. Independent
triangle comparisons confirm unchanged full-assembly geometry within
0.000001 m; all 112 Blender sources and inspection sets, and the other 110 runtime
copies, remain unchanged. These checks establish local functionality, not a
full-battle frame-rate or real installation guarantee.

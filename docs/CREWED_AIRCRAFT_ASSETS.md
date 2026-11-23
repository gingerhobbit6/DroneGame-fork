# Crewed aircraft exterior studies

Six original Blender studies extend the inspection catalogue: `dauphin`, `chinook`, `merlin`, `a400m`, `typhoon` and `boeing747`. They are editable exterior prototypes with metre-scale GLB exports. Version 0.22.0 adds their reduced models to live transit traffic and replay, alongside Apache. They are not player-controlled aircraft. See [live integration](LIVE_MODEL_INTEGRATION.md).

The blue helicopter is represented by an **AS365N3 Dauphin** in a blue/white appearance seen in public photographs. This does not assert a current SAS aircraft assignment or classified equipment fit. The Chinook is a **RAF** support helicopter, which supports the British Army. The naval choice is **Royal Navy Merlin Mk2**. The aeroplanes are **RAF Atlas C1/A400M**, **Typhoon FGR4**, and **747-8 Intercontinental**, not a generic 747 assembled from different variants.

## Reference decisions and comparison

| Asset | Public references and dimensions | Features checked in rendered views |
|---|---|---|
| Dauphin | Eurocopter AS365N3 technical document: 11.63 m body, 13.73 m overall, 11.94 m rotor, 1.10 m Fenestron. EASA distinguishes the N3 ten-blade tail fan. Public DCRH photographs establish the blue/white appearance. | Four main blades, open ten-blade Fenestron, twin engine fairing, window arrangement, stripe and tailplane endplates. |
| Chinook | RAF: approximately 30.14 m overall with rotors, 18.29 m rotor diameter and 5.77 m height. Boeing/RAF/MOD photographs establish tandem rotors and conventional side tanks. | Two three-blade rotors, raised rear pylon, side engine barrels, closed ramp, fuel sponsons and wheel layout. Forward glazing was extended after the first render left too much blank nose. |
| Merlin Mk2 | Royal Navy/MOD images and infographic. Public rotor diameter about 18.59 m; quoted length varies with measurement convention and rotor position. | Five BERP-style main blades, four tail blades, three engine fairings, wheeled gear, cabin windows and shallow ventral radar fairing. Forward glazing was enlarged after inspection. Port-side views expose the tail rotor. |
| A400M | EASA type data: 45.091 m length and 42.357 m span. RAF/MOD flight photographs. | High wing, four engines with eight blades each, T-tail, gear fairings and upswept rear body. Tailplane placement was corrected to stay inside the intended length. Gear and ramp are closed. |
| Typhoon | RAF, DE&S and Eurofighter references; approximately 15.96 m length and 10.95 m span. | Delta planform, forward canards, twin chin intakes/exhausts, single canopy, offset nose sensor and wingtip defensive-aids pods. Clean flight configuration. |
| 747-8 | Boeing and Lufthansa: 76.3 m length, 68.4 m span. Published 19.4 m height is not the gear-up mesh height. | Extended upper-deck hump, two window levels forward, four engines, swept wing with raked tips and conventional tail. Generic white/blue finish, no airline branding. |

Rotors are independently parented and animate around their correct exported axes. Chinook rotors counter-rotate; Atlas propeller directions are paired. Animation rates are visual settings, not published RPM values.

All six were inspected in studio, top, front and side renders. These capture the main recognition features, but surfaces remain simplified. The rounded helicopter cabin sections, cockpit construction, antennas, panel seams, engine details and markings are approximate. These should not be described as photorealistic scans or exact CAD replicas. There are no animated doors, retracting landing gear, interiors, pilots or aerodynamic control surfaces.

## Files

- Sources: `art/<id>/<id>.blend`, with packed original procedural textures.
- Runtime-ready exports: `frontend/public/assets/<id>/<id>.glb` and `manifest.json`.
- Viewer: `/drones.html?asset=<id>`.
- Comparison renders: `output/aircraft/<id>-studio.png`, `-top.png`, `-front-proof.png`, `-side-proof.png`.
- Builders and reference catalogue: `tools/blender/*_airframe.py`, `crewed_surfaces.py`, `airliner_parts.py`, `drone_catalogue_crewed.py`.

Source coordinates are metres, Z up, nose towards -Y. GLBs are metres, Y up, nose towards +Z. Uniform root resizing also scales pivots. A frozen-rotor bounding box is not the full swept rotor envelope, so viewer framing allows the entire moving disc.

Rebuild an individual study with the existing `build_drones.py --asset <id> --render` Blender command. The [air traffic plan](AIR_TRAFFIC_PLAN.md) records implemented scheduling, classification and persistence, with remaining limitations.

## Sources

- [AS365N3 Eurocopter technical document, supplier-hosted](https://aviapages.com/media/2022/03/22/TD_AS365_N3.pdf), [EASA AS365/EC155 evaluation](https://www.easa.europa.eu/sites/default/files/dfu/EASA-OEB-Final-Report-Eurocopter_AS365_EC_155%20B--B1-02-08022012.pdf), [DCRH photographs](https://www.dcrh.co.uk/galleries-about-david/military-on-salisbury-plain/2020-military-on-salisbury-plain/).
- [RAF Chinook](https://www.raf.mod.uk/aircraft/current-aircraft/chinook1/), [Boeing H-47](https://www.boeing.com/defense/military-rotorcraft/h-47-chinook), [MOD photograph/report](https://www.gov.uk/government/news/chinook-crew-hit-by-bullets-are-commended).
- [Royal Navy Merlin](https://www.royalnavy.mod.uk/equipment/aircraft/merlin), [MOD Merlin infographic](https://assets.publishing.service.gov.uk/media/5a75b5a1e5274a43682995ef/Merlin_Infographic.pdf), [Mk2 introduction photograph](https://www.gov.uk/government/news/royal-navys-next-generation-helicopters-ready-for-action).
- [RAF Atlas](https://www.raf.mod.uk/aircraft/current-aircraft/atlas-c1-a400m/), [EASA A400M type data](https://www.easa.europa.eu/en/downloads/7276/en), [MOD delivery photographs](https://www.gov.uk/government/news/first-uk-a400m-atlas-delivered-to-the-raf).
- [RAF Typhoon](https://www.raf.mod.uk/aircraft/current-aircraft/typhoon-fgr41/), [DE&S Typhoon photographs](https://www.des.mod.uk/our-projects/raf-procurement-support/typhoon/), [Eurofighter](https://www.eurofighter.com/the-aircraft).
- [Boeing 747-8 photographs](https://www.boeing.com/commercial/747-8), [Lufthansa 747-8 dimensions](https://www.lufthansagroup.com/en/company/fleet/lufthansa-and-regional-partners/boeing-747-8.html).

References were used for inspection. Their photographs are not distributed with the original models or textures.

## Export measurements

| Asset | Triangles | Exported meshes | GLB size (decimal MB) |
|---|---:|---:|---:|
| `dauphin` | 9,936 | 14 | 3.54 |
| `chinook` | 20,932 | 14 | 4.02 |
| `merlin` | 12,832 | 13 | 3.80 |
| `a400m` | 15,676 | 20 | 3.80 |
| `typhoon` | 5,196 | 9 | 3.51 |
| `boeing747` | 18,364 | 8 | 3.82 |

The [gallery](../output/aircraft/collection-gallery.html) and [contact sheet](../output/aircraft/collection-gallery.png) show actual Blender renders at independently fitted scales. The final Merlin studio and side cameras inspect its port-side tail rotor.

## Verification

All six editable sources passed packed-resource, pivot, uniform-resizing and consolidation audits. All six production exports passed detailed browser controls, motion/static behaviour, five views and desktop/phone checks. The full 77-entry selector walk completed without browser errors; production GLBs and manifests match their source hashes. The combined evidence is in `output/vehicles/source-audit-23.json` and `collection-77-report.json`. The build and Blender Python syntax checks passed. These checks validate the inspection assets, not live flight behaviour or multi-aircraft performance.

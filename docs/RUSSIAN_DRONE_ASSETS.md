# Russian drone Blender collection

Current status: version 0.22.0 uses reduced copies in live play and replay. See [Live model integration](LIVE_MODEL_INTEGRATION.md); the original inspection studies and evidence below are retained.

This extends the [Orlan and Shahed studies](DRONE_ASSET_STUDIES.md) to every
aircraft labelled `origin: 'Russia'` in the game's current drone catalogue.
Research and original modelling were performed on 15 November 2026. The six
new models are Geran-2, Geran-3, Lancet-3, Molniya-2, KVN and Gerbera. Orlan-10
was already complete. Iranian-origin and commercial aircraft used by Russia
remain separate catalogue categories.

## Inspect and reproduce

Start the frontend with `npm --prefix frontend run dev`, then open any study:

| Aircraft | Interactive inspection | Chosen appearance |
|---|---|---|
| Geran-2 | [Open](http://127.0.0.1:5199/drones.html?asset=geran2) | Dark piston-powered Russian derivative |
| Geran-3 | [Open](http://127.0.0.1:5199/drones.html?asset=geran3) | Early dark jet configuration, dorsal intake, no propeller |
| Lancet-3 | [Open](http://127.0.0.1:5199/drones.html?asset=lancet3) | Original equal-area double-X wings |
| Molniya-2 | [Open](http://127.0.0.1:5199/drones.html?asset=molniya2) | Grey covered airframe, two tractor propellers |
| KVN | [Open](http://127.0.0.1:5199/drones.html?asset=kvn) | Yellow rectangular frame, four three-bladed rotors |
| Gerbera | [Open](http://127.0.0.1:5199/drones.html?asset=gerbera) | Pale foam baseline, black tape, central fin |
| Orlan-10 | [Open](http://127.0.0.1:5199/drones.html?asset=orlan10) | Previously researched conventional-tail airframe |

The selector also retains Shahed-136 and Apache. Overview, side, front, top,
detail and wireframe controls are available. Illustrative motion starts paused.
The jet has no propeller control. Molniya's two propellers and KVN's four rotors
have separate pivots.

For each catalogue key, editable geometry and packed original textures are in
`art/<key>/<key>.blend`. The self-contained runtime model and provenance manifest
are in `frontend/public/assets/<key>/`. Studio and orthographic renders are in
`output/drones/`. These are actual Blender meshes and exports.

```powershell
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python tools/blender/build_drones.py -- --asset gerbera --render
```

Replace `gerbera` with another key or `all`; omit `--render` for exports only.
Blender 5.2.4 LTS was used. The authoring catalogue is
`tools/blender/drone_catalogue.py`; each type has its own geometry module.
Blender, the scripts, generated textures and existing Three.js viewer require
no paid models, add-ons or cloud generation services. Reference-photo rights
remain with their owners; no reference photograph is distributed or baked into
these assets. No project licence was changed.

## Photographic evidence and configuration choices

**Geran-2.** The [Moldovan President's Office photograph, 13 February 2025](https://commons.wikimedia.org/wiki/File:Geran-2_drone_in_the_South_of_Moldova,_13_February_2025.jpg)
supports the dark fin and yellow designation. A [Scott Peterson/Getty exterior photograph reproduced by TVP World](https://tvpworld.com/91926591/pentagon-weighs-ukrainian-drone-interceptors-to-counter-iranian-uavs)
supports the rounded nose, blended shoulders and broad panel outlines. A
[rear photograph accompanying UNN's 9 September 2025 report](https://unn.ua/en/news/russia-is-modernizing-geran-2-drones-using-foreign-components-over-100-of-which-have-been-identified-hur)
corroborates the dark rear airframe and small upper-surface rods, but has weaker
photographer attribution. All three images were inspected. Shared geometry
comes from our original Shahed study; panels, finish and exterior fittings
distinguish this Russian interpretation. No real serial number is reproduced.

**Geran-3.** [HUR's aircraft record](https://war-sanctions.gur.gov.ua/en/page-geran3)
identifies the type. The recovered-aircraft photograph credited to Ukrainian
Intelligence Services in [Army Recognition's September 2025 report](https://www.armyrecognition.com/archives/archives-aerospace-defense/defense-news-aerospace-2025/intelligence-ukraines-capture-of-geran-3-drone-exposes-western-tech-components-inside-russian-weapon)
was inspected for the dorsal fairing and silver rear nozzle. Its accompanying
schematic renders were kept distinct from the genuine photograph. A
[Masoud Shahrestani/Tasnim Shahed-238 photograph, August 2024](https://commons.wikimedia.org/wiki/File:August_2024_National_Aerospace_Park_tour_for_journalists_(20).jpg)
provides a related-family crosscheck, not proof of exact Russian details.
The model depicts this early appearance, without later Geran-4/5 features.

**Lancet-3.** [ZALA's original June 2019 photographic gallery](https://zala-aero.com/news/kalashnikov-predstavil-vysokotochnyj-udarnyj-bespilotnyj-kompleks-zala-lancet/)
provides side, front-quarter and rear views of an actual specimen. Its equal
X-wing sets, faceted grey body, rounded forward housing and rear pusher guide
the model. The [manufacturer's August 2024 presentation](https://zala-aero.com/en/news/zala_predstavlyaet_complex_lancet-e/)
was also inspected to distinguish the later 51-E and 52-E layouts. This is not
claimed to be the newest Lancet. Exact specimen-to-production-block identity
in the original family gallery remains moderately certain.

**Molniya-2.** The [Mil.ru still dated 4 February 2025](https://commons.wikimedia.org/wiki/File:Molniya-2.png)
shows two wing-mounted tractor propellers, a rounded grey cover and pale straight
wings. [Zenwort's museum photograph, 2 July 2026](https://commons.wikimedia.org/wiki/File:Atlant-Aero-Molnija_(wreckage)_%D0%BC%D0%BE%D0%BB%D0%BD%D0%B8%D1%8F_20260702_02cr.jpg)
cross-checks the conventional tail and rectangular surfaces. Damage and missing
parts on the museum specimen are not modelled as normal production features.
This evidence corrected the initial one-propeller assumption.

**KVN.** [HUR's aircraft photograph](https://war-sanctions.gur.gov.ua/en/uav/486)
and the [maker-credited front-quarter photograph reproduced by UNITED24](https://united24media.com/war-in-ukraine/can-fiber-optic-drones-be-stopped-how-ukraine-faces-the-unjammable-threat-12502)
show the yellow rectangular frame, broad diagonal webs, four three-bladed
propellers, twin upper blocks and front camera. A [second maker-credited photograph](https://novvedomosti.ru/articles/subject/57052/)
supports the closed lower shell's general appearance. The front camera resolves
an orientation ambiguity in the overhead view. The lower canister is opaque
decorative geometry; it contains no internal model.

**Gerbera.** [HUR's aircraft card](https://war-sanctions.gur.gov.ua/en/uav/329)
shows the type's single central fin and clipped delta. Two pale-airframe
[HUR photographs reproduced by Ukrainska Pravda, 18 November 2024](https://www.pravda.com.ua/eng/news/2024/11/18/7485102/)
were inspected for the chamfered foam fuselage, taped edges, fin braces and
wooden pusher. Direct access to the original HUR article returned HTTP 403;
the explicitly credited photographs were accessible through that mirror.
The model follows this white baseline, not the later Gerbera-2 or a mixture
of the white and dark specimens.

## Scale and accuracy limits

Published external dimensions help establish display scale, but these are
photograph-informed visual interpretations, not surveyed CAD. The
[GICHD identification guide](https://www.gichd.org/fileadmin/user_upload/Explosive_Ordnance_Guide_for_Ukraine__GICHD_-_Third_edition__v06_WEB.pdf)
supports roughly 3.5 m length and 2.5 m span for the Shahed-136/Geran family,
and 1.65 m length with a stated 1 m width for Lancet. The Lancet model interprets
that width as diagonal tip-to-tip span, giving about 0.71 m projected horizontal
and vertical bounds. This is an inference from the side photograph.

Geran-3's span is less certain: published groupings disagree. Its 2.5 m artwork
span is family-derived, not a measured value for the pictured aircraft.
Molniya-2, KVN and Gerbera scale is explicitly approximate because the inspected
primary sources did not provide reliable overall measurements. Fine panel
positions, blade contours, hidden surfaces, small fittings and clean finishes
are artistic estimates. The model dimensions reported by the exporter measure
the artwork, not the real aircraft.

The exports use metres, glTF Y up and +Z forward. Fixed-wing propellers rotate
about local Z; KVN rotors rotate about Y. Authoring uses Blender Z up and -Y
forward. The studio floor, lights and cameras are excluded from the export.
Display clearance remains above the root origin, so scenario integration needs
recentred visual anchors and the game's metre-to-scene conversion.

These are inspection assets. Existing scenario model factories, gameplay and
deterministic simulation rules remain unchanged. Before using this detail level
across a battle scene, add distance LODs and test simultaneous-aircraft texture,
geometry and draw-call budgets. Closer photorealism also needs surface-specific
UVs, restrained wear and additional photographic angles.

## Render comparison and validation

Each first-pass model was rendered in studio, top, level front and level side
views, then compared with the actual photographs. A separate review also
checked the exported meshes, resource boundaries and camera framing.

| Finding from comparison | Correction |
|---|---|
| Geran-3 intake looked like a flat capped tube | Blend its fairing into the spine and add an arched lip with a shallow opaque recess |
| Lancet's forward face was too vertical and circular | Enlarge the rounded upper housing and slope the lower face back; add the photographed narrow red tail band |
| Molniya seams and lower strips appeared detached | Remove unsupported seam cords, fit the finer wing seams to the skin and seat the lower strips |
| KVN frame was too brown and had overlapping surfaces | Adjust towards the photographed yellow, trim overlapping webs, smooth the lower shell and remove unsupported square feet |
| Gerbera tape and braces floated above the skin, and its hub had a visible gap | Fit tape and seams to the skin, seat the braces and join the decorative rear housing to the hub |
| Small aircraft appeared too distant in studio renders | Calculate bounds from evaluated mesh vertices, including curves, before framing |
| Geran-2 lettering depended on an external system font | Convert the designation into editable mesh geometry before saving the source |

The Gerbera's overall wing and fin silhouette was retained after comparison.
Closed covers are an interpretation of the
photographed inspected aircraft's open bays. The small lower Molniya strips and
obscured underside details remain lower-confidence approximations; launch
equipment is excluded. Reference material has not been used to construct
functional systems.

Final checks on 15 November 2026:

- **520 tests passed** across the Apache, drone, Russian roster, viewer UI,
  generated-export and boundary suites. They cover the full Russian-origin
  roster, trusted catalogue selection, zero/two/four moving parts, initial
  rotor phases, missing pivots, camera framing, load recovery and context loss.
- Blender builds, GLB exports and all four final rendered views passed for each
  new type. Python compilation passed. The final Lancet studio was reframed
  again after the precise-bounds correction to keep every wingtip visible.
- All six saved `.blend` files reopened successfully, retaining 38 to 100
  individually editable mesh parts, three packed image maps each and no
  external font dependency.
- Production frontend build passed, retaining the existing large-chunk warning.
  SHA-256 checks confirmed all nine production GLBs match their source files.
  No production dependencies were added.
- The production viewer passed propeller/rotor start and stop, wireframe,
  five camera presets, hidden jet motion controls and switching through all
  nine studies. No uncaught browser page errors were recorded.
- Desktop 1536 × 1024 and portrait 393 × 852 captures were produced and inspected.
  The phone layouts have no horizontal overflow or controls below the viewport.
  Final visual review also prompted mirroring Lancet's detail camera and
  darkening subtitle text. The 42 Russian preview tests passed again after the
  camera change; the rebuilt desktop/phone close-ups were rechecked. Sampled
  phone subtitle contrast improved to at least 5.3:1 against the visible wing.
- Independent code/security review checked embedded resources, fixed asset
  selection, moving-node axes, exported geometry and portable source resources.
  No blocking issue remains. No separate automated security scanner was run.
- `git diff --check` passed. Full simulation/backend suites and coverage were
  not rerun for this isolated asset work.

| New export | Triangles | Meshes | Materials | GLB size | Studio draw calls |
|---|---:|---:|---:|---:|---:|
| Geran-2 | 24,392 | 9 | 6 | 4.18 MB | 19 |
| Geran-3 | 21,692 | 5 | 5 | 3.94 MB | 11 |
| Lancet-3 | 10,848 | 10 | 8 | 3.63 MB | 21 |
| Molniya-2 | 8,364 | 9 | 7 | 3.63 MB | 19 |
| KVN | 13,064 | 14 | 6 | 3.80 MB | 29 |
| Gerbera | 7,068 | 9 | 7 | 3.81 MB | 19 |

Each final production study received a 120-frame desktop cadence sample.
Median frame spacing was 16.7 ms for all six, with 95th percentiles between
16.8 and 16.9 ms, about 60 fps on this machine. This measures one displayed
model including the studio, not GPU-only execution or a full game scenario.
The six new GLBs total 22,995,972 bytes and are loaded one at a time by the viewer.

The contact sheet is `output/drones/russian-roster.png`. Actual browser captures,
initial comparison renders and verification logs remain in `output/drones/`.
Changes are local on `codex/apache-blender-study`; no commit or push was made.

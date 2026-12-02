# Apache Blender asset study

Current status: version 0.22.0 uses a reduced copy in live transit traffic and replay. See [Live model integration](LIVE_MODEL_INTEGRATION.md); the original inspection study and evidence below are retained.

This is an original AH-64E-inspired visual asset and an interactive Three.js
inspection page. It exercises Blender authoring, embedded PBR textures, GLB export,
and independently animated rotors. It does not add helicopter behaviour to the
simulation or change the game's sensor and weapon figures.

## Open and rebuild

Run the existing frontend development server, then open
<http://127.0.0.1:5199/apache.html>. The production frontend build also includes
`apache.html`, so the usual backend serves it at <http://localhost:8200/apache.html>.

```powershell
npm --prefix frontend run dev
```

Use the view buttons or drag to orbit; scroll or use `+` and `-` on the focused
canvas to zoom. Rotors and wireframe are explicit toggles. Animation is visual,
not a representation of rotor speed or flight physics.

The editable source is `art/apache/apache.blend`. The self-contained game asset is
`frontend/public/assets/apache/apache.glb`, accompanied by a generated manifest.
The Python authoring scripts under `tools/blender/` reproduce both files, including
the original paint textures. Blender is an authoring tool only; players do not
need it installed.

With Blender available on PATH:

```powershell
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python tools/blender/build_apache.py -- --render
```

Omit `-- --render` to export without producing the optional Cycles studio image.
The render is written to `output/apache/apache-studio.png`. Rendering uses OptiX
when available, otherwise CPU. Blender 5.2.4 LTS was used for this study. Its
official Windows portable download was verified against the published SHA-256:
`bbd78f8931dc940444da4ff2983374930f9f5c092ae0e330588e9760bb9d967c`.
The portable tool is stored outside the repository, under
`%LOCALAPPDATA%\SiteGuard\tools\blender-5.2.4-windows-x64\`.

## Reference comparison

The target is the external appearance of a current AH-64E with Longbow radar.
The primary visual reference is Boeing's photograph labelled as the Version 6.5
first flight, supported by its E-model silhouette and banking-aircraft photograph:

- [Boeing Apache page and gallery](https://www.boeing.com/defense/military-rotorcraft/ah-64-apache)
- [Boeing's Version 6.5 photograph and explanation](https://www.boeing.com/features/2025/05/transforming-the-ah-64-apache-for-the-future)
- [British Army AH-64E description and published dimensions](https://www.army.mod.uk/learn-and-explore/equipment/aircraft/ah-64e-apache-attack-helicopter/)

Boeing distinguishes the photographed E-model from its future Modernized Apache
concept. The latter was not used as an external shape reference. Software changes
between E-model versions cannot be established from external photographs, so this
asset is not claimed to reproduce every Version 6.5 feature.

| Feature | First-pass discrepancy | Revision from the photographs |
|---|---|---|
| Fuselage | Rounded, narrow belly | Flatter armour sides and broader avionics cheeks |
| Canopy | Excessive glazing and bright framework | Smaller, darker panes, opaque separation panels and subdued frames |
| Engines | Exposed bright fan spokes and simple rear boxes | Dark recessed intakes and angular upturned exhaust housings |
| Nose | Small spherical optics | Broad asymmetric lower sensor housing and squat upper housing |
| Tail | Boom and horizontal stabiliser too high | Downward taper, lower stabiliser and revised fin silhouette |
| Landing gear | Long tail-wheel stilt and heavy tread blocks | Shorter tail gear, forward main gear and restrained tyre grooves |
| Radar | Large flattened ellipsoid | Smaller rounded drum with flatter crown |
| Finish | Shiny silver trim | Darker matte grey-olive paint and subdued fittings |

Photographs are reference-only and are not bundled. Geometry and textures are
original. No third-party model, paid add-on, paid asset service or cloud generation
service was used.

## Runtime contract and limits

- Metres, glTF Y up, nose along +Z; the source uses Blender Z up and nose along -Y.
- `main_rotor` rotates locally about Y and `tail_rotor` about X after export.
- Fixed geometry is joined by material and moving assembly to limit draw calls.
- Textures are embedded in the GLB. The preview rejects external resource origins.
- The preview validates finite geometry, transforms, bounds and named rotor nodes.
- Detailed views use shared materials, with explicit disposal on invalid loads.
- The simulation, its deterministic results and its existing model factories are unchanged.

This remains an approximate visual prototype. Exact canopy profiles, the tail
rotor attachment, cockpit equipment, small antennas, markings, panel layout and
surface wear need further reference-driven art work for close-up photorealism.
There are no distance LODs yet. Scene-wide performance with many helicopters has
not been established by the single-asset preview.

## Validation

The focused suite covers geometry rejection, rotor axes, wireframe restoration,
shared resource disposal and portrait camera fitting. The repository boundary
suite checks file lengths and separation from simulation/UI layers.

```powershell
cd frontend
npx vitest run tests/apache-preview.test.js tests/boundary.test.js --maxWorkers=1 --no-file-parallelism
npm run build
```

Validation on 15 November 2026:

- 447 tests passed across the focused Apache and repository boundary suites.
- Python compilation and an actual Blender build/export/render passed.
- Vite production build passed, retaining the existing large-bundle warning.
- Browser controls passed in both development and the built production preview:
  camera presets, rotor start/stop and wireframe.
- Desktop (1536 × 1024) and portrait (393 × 852) views were visually inspected;
  the portrait page has no horizontal overflow and fits the whole overview.
- Missing-model retry, context loss during a delayed load, and reduced-motion
  initialisation passed browser checks with deliberately injected failures.
- The exported model has 49,080 triangles, 18 meshes and 11 materials, roughly
  6.2 MB including textures. The studio draws 37 calls including shadows and ground.
- A 120-frame desktop sample measured median 16.7 ms and 95th percentile 16.9 ms
  between animation frames, about 60 fps on this machine. This is browser frame
  cadence for one aircraft, not a multi-aircraft benchmark or GPU-only timing.
- Read-only code and security review checked local asset loading, finite geometry,
  no external texture URLs, resource cleanup and moving-part transforms. Two
  findings, portrait framing and recovery during loading, were fixed and checked.

Full simulation/backend suites and coverage were not rerun for this isolated
visual study. Runtime screenshots and the Cycles image are under `output/apache/`.

# Additional vehicle exterior studies

This collection covers the seven carrier entries found in the separate Claude vehicle roster on 16 November 2026: `boxer`, `mansv`, `landrover`, `jackal`, `foxhound`, `van` and `lorry`. Together with six crewed aircraft and ten projectile assets, the inspection catalogue now has 77 models. The carrier audit is recorded in `output/drones/catalogue-gap-audit-20261116.json`.

The deliverables are editable Blender sources, original geometry and materials, self-contained GLBs, manifests and four comparison views. Version 0.22.0 added these carriers to the active catalogue, deployment packs and nearby live/replay visuals. Version 0.23.0 adds named mounting positions and clearance restrictions, drawing exactly the selected equipment on one carrier. See [Vehicle mounting](VEHICLE_MOUNTING.md) for capacities and installation assumptions. The active Claude checkout is not modified or merged by this work. See [live integration](LIVE_MODEL_INTEGRATION.md).

## Selected configurations

| Game ID | Artwork | Scale and configuration decision |
|---|---|---|
| `boxer` | Unarmed Boxer 8×8 APC-style carrier | Closed mission module, no optional roof station. ARTEC lists a 7.93 × 2.99 × 2.38 m hull. The plain configuration is an interpretation of the photographed APC family. |
| `mansv` | MAN HX60 / SV 6-tonne 4×4 | Empty dropside cargo bed. The MOD sheet gives 7.9708 × 2.550 × 3.110 m maximum dimensions, differing from the game's earlier approximation. |
| `landrover` | Wolf 110 single-cab pickup | Specific photographed ex-MoD short-canvas-cab conversion, not a claim that every fleet Wolf has this body. |
| `jackal` | Supacat Jackal 2 | Open carrier, seats and roll cage; no mounted weapon. |
| `foxhound` | Foxhound protected patrol vehicle | Closed patrol body and hatches, desert finish. Army dimensions: 5.32 × 2.10 × 2.35 m. |
| `van` | Ford Transit V363 L3H3 | White high-roof closed panel van. 5.981 m length, 3.750 m wheelbase, 2.059 m body width and 2.474 m mirror width. |
| `lorry` | 2017 DAF LF 4×2 day cab | White 18-tonne rigid chassis with a representative 9.1 × 2.55 × 3.5 m box-body envelope. Body length and wheelbase are artwork choices, not a universal LF specification. |

Dimensions in this table are length × width × height unless otherwise stated. Mirrors, spare tyres, snorkels and other fittings can extend beyond published body dimensions. Exact exported bounds belong to each manifest and are used to frame the viewer. They must not be substituted silently for vehicle footprints, collision shapes or carrying capacities.

## Files and reproduction

- Editable source: `art/<id>/<id>.blend`.
- Export and manifest: `frontend/public/assets/<id>/<id>.glb` and `manifest.json`.
- Proof views: `output/vehicles/<id>-studio.png`, `-top.png`, `-front-proof.png` and `-side-proof.png`.
- Per-model research and comparison notes: `output/vehicles/*-research.md`.
- Viewer: `/drones.html?asset=<id>` in both development and production builds.
- Authoring catalogue: `tools/blender/drone_catalogue_carriers.py`.

Run Blender from the repository root:

```text
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python tools/blender/build_drones.py -- --asset boxer --render
```

Replace `boxer` with any of the seven IDs. Source scenes use metres, Z up and nose towards −Y. Exports use metres, Y up and nose towards +Z. A single root controls uniform resizing; wheels use named local-X pivots. Existing vehicle renderers and simulation dimensions are unchanged.

Reference photographs inform shape and proportions but are not included as textures or redistributed in the asset folders. All generated material maps are original. Research notes distinguish observed features, configurable options and approximate hidden surfaces.

## Validation

All seven models have Blender sources, embedded-texture GLBs and four rendered views. Actual photographs were inspected alongside those renders. Corrections included painted Boxer louvres and towing eyes, a seated MAN cargo bed with supporting crossmembers, and conforming Transit glazing, headlights and side trim. The Wolf is the specific photographed pickup conversion. Jackal's authored roll-cage height is an approximation and should not be presented as a verified interpretation of the Army's smaller published height.

| Asset | Triangles | Exported meshes | GLB size (decimal MB) |
|---|---:|---:|---:|
| `boxer` | 65,884 | 42 | 6.46 |
| `mansv` | 45,592 | 35 | 6.12 |
| `landrover` | 47,012 | 35 | 5.99 |
| `jackal` | 59,088 | 29 | 6.75 |
| `foxhound` | 42,060 | 29 | 5.63 |
| `van` | 71,592 | 22 | 6.95 |
| `lorry` | 47,944 | 29 | 5.78 |

The [gallery](../output/vehicles/collection-gallery.html) and [contact sheet](../output/vehicles/collection-gallery.png) show unretouched Blender renders, independently framed. These are recognisable exterior prototypes with simplified surfaces, clean materials and approximate fittings. They are not photorealistic or surveyed models.

All 23 additions in this milestone passed editable-source audits, including packed resources, motion pivots, uniform 0.5×/2× resizing and unchanged bounds after export consolidation. The full 77-entry production selector and detailed desktop/phone checks of all 23 additions passed, with no page, console, network errors or warnings. All 77 production GLB/manifest copies match their source files; the earlier 54 exports are unchanged. Evidence is in `output/vehicles/source-audit-23.json` and `collection-77-report.json`.

The production build and syntax checks for all 96 Blender Python files passed. The existing large-JavaScript-chunk warning remains. Individual-model browser samples measured 16.6-16.7 ms median and 16.8-17.0 ms 95th percentile across the additions, with background test activity on the machine. These are single-model inspection results, not many-vehicle battle benchmarks. Final simulation and test-suite evidence is recorded in the development story.

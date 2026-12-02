# Remaining effector and generic drone artwork

Research checked on 16 November 2026. These nine original Blender exports close the remaining generic drone and small-launcher/laser artwork gaps. All measurements below describe artwork, not verified engineering specifications. Source photographs are references only and are not textures or distributed game assets.

## Evidence and visual decisions

| Game ID | Reference examined | Exterior represented and uncertainty |
| --- | --- | --- |
| `interceptor` | [Wild Hornets STING page](https://wildhornets.com/en/sting-interceptor), including the manufacturer's frontal flight photograph | Upright cylindrical body, pale nose sleeve, short side stabilisers and four axial propellers. The existing original STING mesh is parked on closed transit cases. The cases are illustrative, not a claim that STING needs a dedicated missile launcher. |
| `interceptor_p1` | [Ukraine Ministry of Internal Affairs photo report, 5 July 2026](https://mvs.gov.ua/news/rozraxunki-bezpilotnikiv-perexopliuvaciv-pidrozdilu-straz-poliuiut-na-vorozi-povitriani-cili-na-limanskomu-napriamku) | The Border Guard photograph shows a dark cylindrical quad with a rounded nose, broad lateral struts and pale rectangular body panels. The parked model adds those pale panels to the existing original P1-SUN exterior. Cases and scale are representative. No JetKiller or long-body variant is asserted. |
| `missile_s` | [Frankenburg product page](https://frankenburg.tech/missile-systems/) and [official test photographs](https://frankenburg.tech/media-assets/) | The current product description specifies up to four canisters. The images examined show open test stands, which do not establish the production launcher's complete shape. The artwork therefore labels its compact tripod and closed four-canister layout as representative. It does not repeat the old procedural two-tube arrangement as if verified. |
| `laser` | [MOD DragonFire article and white demonstrator photograph](https://www.gov.uk/government/news/advanced-future-military-laser-achieves-uk-first), 19 January 2024 | Broad white asymmetric housing, large amber aperture on one side, smaller green aperture below a black camera window on the other, central cover strip and short pedestal. This is the 2024 demonstrator, with a representative closed cabinet and pallet. It is not a claim to depict the later naval installation. |
| `laser_l` | [Rafael Iron Beam brochure](https://www.rafael.co.il/wp-content/uploads/2024/03/iron-beam-39880236.pdf), page 1, and [manufacturer product page](https://www.rafael.co.il/system/iron-beam/) | Tan side yoke and raised protective hood, prominent blue-green main aperture and smaller upper optic. The cabinet and pallet are approximate exterior supports. Concealed rear surfaces, total dimensions and equipment layout are not verified. |
| `spotter` | [HUR Orlan-10 catalogue](https://war-sanctions.gur.gov.ua/en/uav/207/) and the existing Orlan photographic study | Unmarked conventional-tail reconnaissance aircraft using the project's original Orlan-like geometry, uniformly fitted to the generic class's 3.0 m span. This is a class representative, not a new named production variant. |
| `fo` | [HUR KVN catalogue](https://war-sanctions.gur.gov.ua/en/uav/486) and the existing KVN photographic study | Unmarked rectangular-frame quad with a closed lower capsule. Uses the existing original KVN exterior family fitted to the generic class's 0.35 m span. That class scale must not be mistaken for the real KVN's dimensions. No cable spool internals or deployed cable are modelled. |
| `fpv` | [iFlight Europe Chimera7 Pro V2 O4 manufacturer page](https://iflight-rc.eu/en/products/chimera7-pro-v2-o4-gps), its quarter-view product image and the existing COTS visual study | Unmarked carbon-frame hobby quad with camera, strapped upper pack and three-blade propellers. The original category artwork is fitted to the 0.35 m class span. It is not an exact Chimera7 replica and contains no visible munition or electronics. |
| `fw` | [Mohammadreza Jabbari's Qom exhibition photograph, via Commons](https://commons.wikimedia.org/wiki/File:2023_IRGC_Aerospace_Force_achievements_Exhibition_in_Qom_(33).jpg), 16 May 2023, and the existing Shahed photographic study | Unmarked piston-powered delta-wing class representative with tip fins and rear propeller, using the project's original Shahed-family mesh at 2.5 m span. No additional named variant is claimed. The DIA booklet link remains supplemental; its direct download returned HTTP 403 and its images were not claimed as inspected. |

## Authoring and runtime contract

The five ground assemblies have sibling `equipment_mount` and `equipment_head` groups. `equipment_mount` owns the support, and the head's origin is the physical mount point in metres. Their fixed mode preserves compact authored support geometry. The runtime can hide that support and attach the same detailed head to a carrier. Each laser's visual beam starts at its authored optical window, while launcher origins use display positions on the equipment. These anchors do not modify missile speed, hit probability, sensor range or any other simulation behaviour.

The four generic airframes retain individual propeller pivots and are uniformly scaled. Their source files and exports are independent of the existing named aircraft. Reusing original mesh builders keeps photographed silhouettes consistent without copying or modifying an existing `.blend` file.

## Verification record

The MOD DragonFire photograph, Rafael brochure image, Wild Hornets STING photograph, Border Guard P1-SUN photograph and Frankenburg test photographs were opened and visually inspected during authoring. This changed the planned DragonFire from a generic single drum to asymmetric optics, added the P1-SUN pale panels and kept the Frankenburg layout explicitly representative. The HUR Orlan and KVN photographs, iFlight Europe product image and Jabbari's Shahed photograph were also reopened and compared with the generic class renders.

Python syntax checks passed for the four new authoring modules. The nine-entry preview catalogue imports successfully and each ground entry carries equipment and emitter metadata. The first export produced nine complete sets of studio, front and side proofs in `output/equipment/`, and all 27 images were inspected. Camera envelopes and centres were corrected from measured vertex bounds rather than the initial framing estimates.

| Comparison | Result |
| --- | --- |
| STING and P1-SUN parked contact | First side proofs exposed an approximately 5 cm gap between the closed body and pad caused by the original rear aerial extending lower. Added an explicitly representative dark transport cradle beneath each body. The original flying models are unchanged. |
| Mark I silhouette | Four closed canisters, simple cradle and three support legs remain distinct in all three views. Exact production geometry is unverified and labelled as such. |
| DragonFire optics | Unequal amber/green windows and the black upper camera are visible from the front; the pedestal and upper body meet in side view. |
| Iron Beam optics | Large main window, offset upper optic, tan side yoke and raised hood remain recognisable in studio/front/side views. |
| Generic fixed-wing classes | Orlan-like conventional tail and nose propeller remain distinct from the Shahed-like delta, above/below wingtip fins and pusher. |
| Generic quad classes | Rectangular outer frame and closed capsule distinguish fibre-optic from the open-arm FPV and its twin aerials. Propeller pivots and three-blade shapes survive uniform scaling. |

Both corrected interceptor assemblies were re-exported and all six replacement proofs were inspected, with the P1-SUN side proof written at 06:12:38 on 16 November 2026. The transport cradles now meet the pad and closed body in front and side views. Their measured envelopes did not change. All nine final preview envelopes cover the generated geometry within a 1 mm rounding tolerance.

The laser housings and representative stands retain visibly simplified joints, fasteners and surface wear. They are game-ready exterior studies, not photogrammetry or photorealistic CAD replicas. Collection-level binary, browser and runtime validation belongs to the integration evidence.

No reference photograph is redistributed in the game. The assets depict closed exterior shells and contain no functional weapon, laser, guidance or payload internals.

"""Original exterior study of the dark September 2023 Shahed-131 exhibit.

References: S. Hossein Alaei/Fars photograph and DIA's public identification
photographs, recorded in output/drones/shahed131-research.md. Shapes are artistic
approximations, not engineering profiles. No internal or working systems.
"""

import math

import bpy
from mathutils import Vector

from apache_primitives import cylinder, mesh, sphere, tube
from china_delta_parts import fin, propeller, ring, wing_point, wing_seams, wing_skin
from shahed_airframe import shell


def verify_dorsal_covers(body, covers):
    """CPU-check skin clearance between patch samples at export/render detail."""
    modifier = next(item for item in body.modifiers if item.type == "SUBSURF")
    original = modifier.levels
    minimum, maximum, count = math.inf, -math.inf, 0
    direction = Vector((0, 0, -1))
    try:
        for level in sorted({original, modifier.render_levels}):
            modifier.levels = level
            bpy.context.view_layer.update()
            graph = bpy.context.evaluated_depsgraph_get()
            skin = body.evaluated_get(graph)
            for cover, y, length in covers:
                patch = cover.evaluated_get(graph)
                # Quarter-cell samples include vertices and between-column /
                # between-row positions, where coarse patches previously clipped.
                for row in range(1, 48):
                    yy = y + length * (row / 48 - .5)
                    for column in range(1, 32):
                        x = .08 * (column / 32 - .5)
                        origin = Vector((x, yy, 1.5))
                        hit_skin, point_skin, _, _ = skin.ray_cast(origin, direction)
                        hit_patch, point_patch, _, _ = patch.ray_cast(origin, direction)
                        if not hit_skin or not hit_patch:
                            raise ValueError("Shahed-131 cover clearance ray missed")
                        gap = point_patch.z - point_skin.z
                        if not .0004 < gap < .003:
                            raise ValueError(f"Shahed-131 cover clearance {gap:.6f} m")
                        minimum, maximum = min(minimum, gap), max(maximum, gap)
                        count += 1
    finally:
        modifier.levels = original
        bpy.context.view_layer.update()
    print(f"Shahed-131 cover clearance: {count} CPU samples, "
          f"{minimum*1000:.3f} to {maximum*1000:.3f} mm")


def dorsal_covers(body, mats, root):
    """Seat shallow, closed exterior patches on the actual curved skin."""
    bpy.context.view_layer.update()
    skin = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    covers = []
    for y, length in [(-.35, .14), (-.12, .105), (.14, .13)]:
        vertices = []
        for row in range(13):
            yy = y + length * (row / 12 - .5)
            for column in range(9):
                x = .08 * (column / 8 - .5)
                hit, point, _, _ = skin.ray_cast(Vector((x, yy, 1.5)),
                                               Vector((0, 0, -1)))
                if not hit:
                    raise ValueError("Shahed-131 dorsal patch missed the exterior skin")
                vertices.append((x, yy, point.z + .002))
        faces = [(r*9+c, r*9+c+1, r*9+c+10, r*9+c+9)
                 for r in range(12) for c in range(8)]
        cover = mesh("131 seated closed dorsal cover", vertices, faces,
                     mats["panel"], smooth=True, parent=root)
        solid = cover.modifiers.new("Thin closed exterior patch", "SOLIDIFY")
        solid.thickness, solid.offset = .004, -1
        covers.append((cover, y, length))
    verify_dorsal_covers(body, covers)


def central_body(mats, root):
    body = shell("131 short rounded nose and narrow spine", [
        (-1.31, .012, .710, .014), (-1.29, .050, .710, .057),
        (-1.25, .089, .710, .100), (-1.18, .124, .710, .138),
        (-1.08, .144, .710, .154), (-.94, .148, .710, .158),
        (-.80, .145, .710, .154), (-.63, .136, .710, .144),
        (-.38, .120, .710, .129), (-.09, .104, .710, .115),
        (.20, .095, .710, .108), (.49, .101, .710, .111),
        (.74, .116, .710, .118), (.92, .127, .710, .121),
        (1.00, .122, .710, .112), (1.025, .112, .710, .100),
    ], mats["paint"], root)
    ring("131 nose joint", -.81, .146, .710, .155, mats, root, radius=.0013)
    # A restrained red band is visible on the photographed dark exhibit.
    ring("131 muted red nose marking", -.828, .146, .710, .156,
         mats, root, key="marking_red", radius=.0022)
    for y, width, height in [(-.46, .127, .136), (.58, .108, .115)]:
        ring("131 fine spine joint", y, width, .710, height, mats, root)
    dorsal_covers(body, mats, root)


def wings_and_fins(mats, root):
    spec = (1.095, -.79, .61, .985, 1.035, .690, .065)
    for side in (-1, 1):
        wing_skin(side, spec, mats, root, "131")
        wing_seams(side, spec, mats, root, "131")
        # Both DIA recovery photographs and the intact Fars exhibit show fins
        # above the wing only. There is no 136-style ventral fin extension.
        fin(side, 1.095, [(.61, .691), (.75, 1.005), (1.015, 1.022),
                         (1.055, .694)], mats, root, "131 upper-only")
        x = .72
        y, z = wing_point(x, 0, spec)
        cylinder("131 plain leading-edge fitting", (side * x, y + .055, z - .008),
                 (side * x, y - .19, z - .022), .0036,
                 mats["panel"], vertices=12, parent=root)
        for x in (.52, .83):
            y, z = wing_point(x, .89, spec)
            # Small closed external linkage silhouettes seen in the DIA photo.
            tube("131 trailing fitting", [(side * x, y - .035, z + .002),
                 (side * x, y - .01, z + .035),
                 (side * x, y + .07, z + .035),
                 (side * x, y + .095, z + .002)], .0028, mats["metal"], root)
    return spec


def rear_casing(mats, root):
    """Compact closed circular silhouette, distinct from the 136's wide rear."""
    cylinder("131 opaque rear attachment", (0, .995, .710), (0, 1.045, .710),
             .113, mats["dark"], vertices=40, parent=root)
    cylinder("131 compact round rear cover", (0, 1.035, .710), (0, 1.145, .710),
             .110, mats["metal"], vertices=40, radius2=.091, parent=root)
    cylinder("131 closed rear disc", (0, 1.145, .710), (0, 1.158, .710),
             .092, mats["panel"], vertices=40, parent=root)
    # Sparse surface marks suggest the photographed casing without reproducing
    # its mechanical internals or a functional fan/rotary engine assembly.
    for angle in [i * math.tau / 8 for i in range(8)]:
        x, z = .077 * math.cos(angle), .710 + .077 * math.sin(angle)
        sphere("131 rear cover fastener", (x, 1.159, z), (.003, .0015, .003),
               mats["dark"], root, segments=8, rings=4)
    cylinder("131 small rear shaft cover", (0, 1.15, .710), (0, 1.235, .710),
             .043, mats["metal"], vertices=24, radius2=.035, parent=root)
    sphere("131 upper rear closed blister", (0, 1.075, .818),
           (.062, .081, .039), mats["dark"], root, segments=20, rings=10)


def build_shahed131(mats, root):
    """Build the approximate 2.6 m by 2.2 m Iranian exhibition configuration."""
    central_body(mats, root)
    wings_and_fins(mats, root)
    rear_casing(mats, root)
    pivot = propeller(mats, root, 1.245, .710, .34, key="wood", broad=False)
    # The exhibit's yellow-brown blade is near vertical in the source photograph.
    for child in pivot.children:
        if child.name.startswith("Two-blade"):
            child.rotation_euler.y = math.radians(12)
    return {"propeller": pivot}

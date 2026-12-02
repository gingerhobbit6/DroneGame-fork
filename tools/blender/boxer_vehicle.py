"""Plain Boxer APC-style carrier exterior, using the photographed ARTEC chassis.

Metres, nose -Y, up Z, ground Z=0. The closed roof is an illustrative APC
configuration with optional equipment omitted, not an exact national variant.
Only the eight wheels move, about local X. No interiors or equipment slots.
"""

import bmesh

from apache_primitives import box, cylinder, tube
from boxer_parts import bolt, flat_caps, wheel
from boxer_skyranger import AXLES, _hull


ROOF_Z = 2.38


def _carrier_hull(mats, root):
    """Reuse the established chassis, adjusting only this instance to APC roof height."""
    previous = set(root.children)
    _hull(mats, root)
    for obj in set(root.children) - previous:
        if obj.name.startswith("Closed rear mission module"):
            # Preserve the existing underside at 1.59 m, reduce its roof by 20 mm.
            # A 20 mm increase per side seats the inherited applique side plates.
            obj.location.z -= .010
            for vertex in obj.data.vertices:
                vertex.co.x *= 2.90 / 2.86
                vertex.co.z *= .79 / .81
        elif obj.name.startswith("Mission-module side armour slab"):
            for vertex in obj.data.vertices:
                if vertex.co.z > 2.38:
                    vertex.co.z -= .020
        elif obj.name.startswith(("Rear roof service hatch", "Rear hatch low handle",
                                  "Rear upper grab rail")):
            obj.location.z -= .020
        elif obj.name.startswith(("Angled side louvre cover", "Front visible towing eye")):
            # Manufacturer exterior photos show painted covers and towing eyes.
            obj.data.materials[0] = mats["paint"]


def _roof_hatches(mats, root):
    """Closed surface covers: approximate arrangement, not functional hatch hardware."""
    # Four low personnel covers complement the inherited rear roof service cover.
    # ARTEC specifies up to five hatches; photographs do not survey their positions.
    for row, y in enumerate((.40, 1.73), 1):
        for side in (-1, 1):
            x = side * .62
            box(f"Closed personnel hatch {row} gasket", (x, y, ROOF_Z + .003),
                (.91, .91, .014), mats["seam"], bevel=.040, parent=root)
            box(f"Closed personnel hatch {row} cover", (x, y, ROOF_Z + .019),
                (.875, .875, .030), mats["paint"], bevel=.035, parent=root)
            for dx in (-.27, .27):
                box("Hatch external hinge cover", (x + dx, y + .437, ROOF_Z + .024),
                    (.12, .10, .045), mats["paint"], bevel=.009, parent=root)
            # Both feet overlap the closed cover by 4 mm; the shallow grab is cosmetic.
            tube("Closed hatch low grab", [(x - .12, y - .25, ROOF_Z + .030),
                 (x - .12, y - .25, ROOF_Z + .074),
                 (x + .12, y - .25, ROOF_Z + .074),
                 (x + .12, y - .25, ROOF_Z + .030)], .014, mats["paint"], root)
            for dx in (-.36, .36):
                bolt("Hatch external retaining cap", (x + dx, y - .35, ROOF_Z + .033),
                     (0, 0, 1), mats["paint"], root, .017)
    # Shallow module-junction seam, seated on the flat roof, no mounting ring.
    box("Personnel roof forward joint", (0, -.24, ROOF_Z + .001), (2.65, .014, .008),
        mats["seam"], bevel=.002, parent=root)


def _driving_fittings(mats, root):
    """Recognisable front double mirrors and closed rear-view camera cover."""
    for side in (-1, 1):
        box("Mirror bracket seated on glacis corner", (side * 1.447, -3.34, 1.575),
            (.07, .19, .13), mats["paint"], bevel=.012, parent=root)
        tube("Front road mirror support", [(side * 1.445, -3.34, 1.59),
             (side * 1.600, -3.34, 1.59), (side * 1.600, -3.34, 2.24)],
             .023, mats["paint"], root)
        for z, width, height in ((1.99, .255, .36), (2.30, .22, .16)):
            box("Sealed vertical road mirror housing", (side * 1.600, -3.34, z),
                (width, .095, height), mats["rubber"], bevel=.035, parent=root)
            # Reflective surface faces the driver/rear, as on the manufacturer's photo.
            box("Road mirror dark reflective glass", (side * 1.600, -3.285, z),
                (width - .037, .018, height - .036), mats["glass"],
                bevel=.020, parent=root)
    box("Rear view camera closed cover", (0, 3.937, 2.305), (.24, .105, .12),
        mats["paint"], bevel=.018, parent=root)
    flat_caps(cylinder("Rear view camera sealed window", (0, 3.988, 2.305),
                       (0, 3.995, 2.305), .030, mats["lens"], vertices=24, parent=root))


def _finish_instance(root):
    """Keep editable closed meshes outward-facing before the separate export step."""
    for obj in root.children_recursive:
        if obj.type == "CURVE":
            obj.data.use_fill_caps = True
        elif obj.type == "MESH":
            edit_mesh = bmesh.new()
            edit_mesh.from_mesh(obj.data)
            bmesh.ops.recalc_face_normals(edit_mesh, faces=list(edit_mesh.faces))
            edit_mesh.to_mesh(obj.data)
            edit_mesh.free()
            obj.data.update()
            flat_caps(obj)


def build_boxer(mats, root):
    """Return wheel_1l through wheel_4r pivots, local X, on the grounded carrier."""
    root["reference_configuration"] = "ARTEC Boxer APC-style carrier; closed plain roof"
    root["configuration_limits"] = (
        "Illustrative closed hatch layout from APC photographs; optional RWS, aerials "
        "and external mission equipment omitted; no equipment slots or national markings")
    root["scale_basis"] = (
        "ARTEC March 2025: 7.93 m hull length, 2.99 m width, 2.38 m hull roof; "
        "extended mirrors, handles and rear steps exceed the nominal hull envelope")
    # Match the uniform painted hull seen in the January 2025 factory photograph.
    # The shared panel shader is lighter than the paint texture, so use paint locally.
    local_mats = {**mats, "panel": mats["paint"]}
    _carrier_hull(local_mats, root)
    _roof_hatches(local_mats, root)
    _driving_fittings(local_mats, root)
    wheels = {f"wheel_{i}{label}": wheel(f"wheel_{i}{label}", y, side, local_mats, root)
              for i, y in enumerate(AXLES, 1) for label, side in (("l", -1), ("r", 1))}
    _finish_instance(root)
    return wheels

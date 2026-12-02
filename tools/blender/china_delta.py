"""Original exterior studies of FL-300D, Sunflower-200 and ASN-301.

These are three distinct photographed exhibit configurations, not engineering
reconstructions. Public photos and scale uncertainties are recorded in
output/drones/china-delta-research.md. No internal or working systems are modelled.
"""

import bpy

from apache_primitives import box, cylinder, label, mesh, sphere, tube
from china_delta_parts import (fin, propeller, ring, solid_motor_silhouette,
                               wing_point, wing_seams, wing_skin)
from shahed_airframe import shell


def build_feilong300d(mats, root):
    """Grey Zhuhai 2024 hanging exhibit; overall scale remains an art assumption."""
    shell("FL-300D rounded long nose and spine", [
        (-1.75, .014, .735, .014), (-1.73, .074, .735, .073),
        (-1.67, .137, .735, .128), (-1.57, .185, .735, .170),
        (-1.42, .207, .735, .188), (-1.20, .211, .735, .191),
        (-.96, .207, .735, .187), (-.70, .185, .735, .165),
        (-.36, .152, .735, .141), (.04, .143, .735, .128),
        (.44, .137, .735, .119), (.87, .130, .735, .109),
        (1.19, .115, .735, .099), (1.38, .093, .735, .080),
        (1.45, .058, .735, .051),
    ], mats["paint"], root)
    spec = (1.245, -.96, .68, 1.24, 1.23, .705, .090)
    for side in (-1, 1):
        wing_skin(side, spec, mats, root, "FL-300D")
        wing_seams(side, spec, mats, root, "FL-300D")
        # The underside photos clearly show ventral endplates. Their less
        # visible upper extent is deliberately modest, rather than invented.
        fin(side, 1.245, [(.68, .705), (.87, .79), (1.24, .79),
                         (1.29, .36), (1.13, .36), (.84, .59)],
            mats, root, "FL-300D")
        for x in (.40, .72, 1.05):
            y, z = wing_point(x, .91, spec, upper=False)
            box("FL small hinge block", (side * x, y, z - .008),
                (.031, .044, .014), mats["metal"], bevel=.002, parent=root)
        # Small dark flush patches visible in the photographed underside.
        sphere("FL underside flush patch", (side * .66, .19, .662),
               (.014, .021, .0015), mats["dark"], root, segments=12, rings=6)
    ring("FL subtle nose joint", -.83, .198, .735, .179, mats, root)
    box("FL underside rear dark panel", (0, 1.08, .629), (.078, .10, .003),
        mats["dark"], bevel=.008, parent=root)
    cylinder("FL closed rear hub casing", (0, 1.39, .735), (0, 1.62, .735),
             .070, mats["panel"], vertices=28, radius2=.049, parent=root)
    cylinder("FL plain hub connecting cover", (0, 1.61, .735), (0, 1.66, .735),
             .033, mats["metal"], vertices=24, parent=root)
    return {"propeller": propeller(mats, root, 1.67, .735, .43, key="dark")}


def build_sunflower200(mats, root):
    """Solid-nose 2023 display configuration, excluding later wheeled examples."""
    shell("Sunflower oval solid nose and tapered spine", [
        (-1.48, .035, .735, .037), (-1.45, .073, .735, .075),
        (-1.37, .126, .735, .131), (-1.22, .175, .735, .180),
        (-1.01, .193, .735, .192), (-.79, .195, .735, .190),
        (-.61, .187, .735, .181), (-.37, .174, .735, .166),
        (-.02, .152, .735, .142), (.34, .139, .735, .128),
        (.73, .128, .735, .115), (1.04, .120, .735, .107),
        (1.15, .111, .735, .099),
    ], mats["paint"], root)
    spec = (1.245, -.75, .66, 1.17, 1.20, .705, .088)
    for side in (-1, 1):
        wing_skin(side, spec, mats, root, "Sunflower")
        wing_seams(side, spec, mats, root, "Sunflower", panels=False)
        fin(side, 1.245, [(.66, .70), (.86, 1.04), (1.20, 1.04),
                         (1.26, .57), (1.12, .56), (.72, .64)],
            mats, root, "Sunflower")
        x = .85
        y, z = wing_point(x, 0, spec)
        cylinder("Sunflower plain leading-edge rod", (side * x, y + .03, z - .015),
                 (side * x, y - .16, z - .026), .0038,
                 mats["panel"], vertices=12, parent=root)
        for x in (.63, .96):
            y, z = wing_point(x, .9, spec)
            box("Sunflower hinge tab", (side * x, y, z + .005), (.025, .066, .009),
                mats["panel"], bevel=.002, parent=root)
    shell("Sunflower black nose joint", [
        (-.81, .196, .735, .191), (-.805, .197, .735, .192),
        (-.781, .197, .735, .192), (-.776, .196, .735, .191),
    ], mats["dark"], root)
    # The 2023 image shows a small closed cylindrical tip fitting. No mechanism.
    cylinder("Sunflower blunt nose fitting", (0, -1.48, .735), (0, -1.58, .735),
             .036, mats["panel"], vertices=24, radius2=.031, parent=root)
    cylinder("Sunflower nose fitting dark end", (0, -1.581, .735),
             (0, -1.583, .735), .013, mats["dark"], vertices=20, parent=root)
    ring("Sunflower rear skin joint", .90, .125, .735, .112, mats, root)
    solid_motor_silhouette(mats, root, 1.13, 1.49, .735, "Sunflower")
    cylinder("Sunflower plain hub connecting cover", (0, 1.48, .735),
             (0, 1.53, .735), .032, mats["metal"], vertices=24, parent=root)
    return {"propeller": propeller(mats, root, 1.54, .735, .40, key="wood")}


def asn_nose_material():
    material = bpy.data.materials.new("ASN muted ochre display nose")
    material.diffuse_color = (.37, .235, .075, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = material.diffuse_color
    shader.inputs["Roughness"].default_value = .4
    return material


def asn_marking(mats, root, spec):
    x, t = .64, .60
    y, z = wing_point(x, t, spec)
    obj = label("ASN visible model designation", "ASN-301", (x, y, z + .005),
                .087, mats["dark"], (0, 0, 0), root)
    # Built-in Blender font only; mesh authoring text to keep exports portable.
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target="MESH")
    # Project the lettering onto the curved visual skin, avoiding clipped or
    # floating characters when the camera moves around the exhibition model.
    span, lead, tip_lead, rear, tip_rear, _, _ = spec
    for vertex in obj.data.vertices:
        world_x = vertex.co.x + obj.location.x
        world_y = vertex.co.y + obj.location.y
        ratio = world_x / span
        leading = lead + (tip_lead - lead) * ratio
        trailing = rear + (tip_rear - rear) * ratio
        fraction = (world_y - leading) / (trailing - leading)
        _, height = wing_point(world_x, min(1, max(0, fraction)), spec)
        vertex.co.z += height + .002 - obj.location.z


def asn_rear_cowling(mats, root):
    shell("ASN broad rear cowling", [
        (.47, .052, .785, .053), (.50, .151, .785, .150),
        (.61, .197, .785, .181), (.81, .202, .785, .174),
        (1.01, .178, .765, .142), (1.11, .133, .750, .103),
        (1.15, .113, .750, .089),
    ], mats["paint"], root)
    # Opaque shallow mouth cue on the exhibit cowling, with no internal duct.
    sphere("ASN cowling dark front recess", (0, .496, .858),
           (.120, .009, .065), mats["dark"], root, segments=24, rings=12)
    cylinder("ASN cowling rear closed face", (0, 1.11, .750), (0, 1.17, .750),
             .105, mats["panel"], vertices=32, radius2=.073, parent=root)
    cylinder("ASN plain hub connecting cover", (0, 1.16, .750), (0, 1.19, .750),
             .039, mats["metal"], vertices=24, parent=root)
    ring("ASN cowling rear seam", 1.02, .169, .765, .134, mats, root)


def build_asn301(mats, root):
    """Pale grey ASN-301 exhibit, based on Team SM's Eurosatory 2024 photograph."""
    shell("ASN cylindrical forward body and slim spine", [
        (-1.04, .155, .750, .158), (-1.00, .163, .750, .166),
        (-.84, .163, .750, .166), (-.58, .159, .750, .159),
        (-.28, .143, .750, .140), (.04, .127, .750, .122),
        (.39, .114, .750, .108), (.65, .116, .750, .109),
        (.88, .122, .750, .114), (1.06, .105, .750, .093),
    ], mats["paint"], root)
    shell("ASN round tan nose cap", [
        (-1.25, .015, .750, .015), (-1.24, .060, .750, .061),
        (-1.20, .111, .750, .113), (-1.14, .146, .750, .149),
        (-1.06, .163, .750, .166), (-1.015, .163, .750, .166),
    ], asn_nose_material(), root)
    spec = (1.095, -.64, .62, .98, 1.02, .705, .060)
    for side in (-1, 1):
        wing_skin(side, spec, mats, root, "ASN")
        wing_seams(side, spec, mats, root, "ASN")
        fin(side, 1.095, [(.62, .70), (.80, 1.12), (1.08, 1.12),
                         (1.09, .68), (.87, .67)], mats, root, "ASN")
        # Long dark shoulder strips are visible on the 2024 display airframe.
        strip = []
        for step in range(21):
            f = step / 20
            for x, t in [(.17 + .115*f, .05 + .49*f),
                         (.20 + .11*f, .09 + .47*f)]:
                y, z = wing_point(x, t, spec)
                strip.append((side * x, y, z + .004))
        faces = [(i*2, i*2+1, i*2+3, i*2+2) for i in range(20)]
        mesh("ASN flush dark shoulder strip", strip, faces,
             mats["dark"], parent=root)
        y, z = wing_point(.71, .9, spec)
        cylinder("ASN plain trailing fitting", (side * .71, y - .035, z + .005),
                 (side * .71, y + .095, z + .005), .0045,
                 mats["metal"], vertices=12, parent=root)
    ring("ASN nose cap joint", -1.025, .164, .750, .167, mats, root)
    ring("ASN forward skin seam", -.66, .162, .750, .164, mats, root)
    sphere("ASN small closed dorsal cover", (0, -.32, .892),
           (.066, .090, .019), mats["panel"], root)
    asn_rear_cowling(mats, root)
    asn_marking(mats, root, spec)
    return {"propeller": propeller(mats, root, 1.20, .750, .37, broad=True)}

"""Original stock Autel EVO Max 4T and EVO II Dual 640T V3 exterior studies.

Manufacturer product imagery and official 2025 manuals guide the distinct
shells and camera faces. These are visual approximations, with deployed arms,
opaque skins and no added payload, release mechanism or internal equipment.
"""

import math

import bpy
from mathutils import Vector

from apache_primitives import box, cylinder, mesh, sphere, tube
from autel_details import arms, gimbal_mount, glass_disc, shell


def _colour(name, colour, roughness=.4):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    material.diffuse_color = (*colour, 1)
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Roughness"].default_value = roughness
    return material


def _max_shell(mats, root):
    shell("Max tall lower body", [(-.055, .029, .688, .757),
          (-.045, .043, .678, .766), (.020, .046, .673, .770),
          (.095, .041, .677, .770), (.118, .032, .684, .762),
          (.124, .027, .692, .755)], mats["panel"], root)
    shell("Max long sculpted upper cap", [(-.126, .031, .751, .761),
          (-.121, .046, .749, .770), (-.106, .050, .749, .775),
          (-.060, .047, .754, .779), (.030, .047, .759, .780),
          (.111, .041, .758, .779), (.128, .034, .759, .774)], mats["paint"], root)
    for side in (-1, 1):
        tube("Max upper skin seam", [(side * .048, -.105, .753),
             (side * .047, -.059, .758), (side * .047, .030, .762),
             (side * .041, .11, .762)], .0006, mats["seam"], root)
        for offset in range(4):
            box("Max side cooling recess", (side * .046, .041 + offset * .007, .729),
                (.001, .0025, .025), mats["dark"], bevel=.0005, parent=root)
        box("Max battery side catch", (side * .043, .097, .734), (.004, .022, .025),
            mats["panel"], bevel=.002, parent=root)
    cylinder("Max top beacon plinth", (0, -.070, .778), (0, -.070, .782),
             .009, mats["panel"], vertices=24, radius2=.007, parent=root)
    for y in (-.018, .053, .101):
        cylinder("Max upper visual fitting", (0, y, .778), (0, y, .781),
                 .0048, mats["metal"], vertices=20, parent=root)
    box("Max rear battery face", (0, .121, .725), (.055, .003, .066),
        mats["panel"], bevel=.006, parent=root)
    glass_disc("Max rear power button", (0, .124, .719), .0055, (0, 1, 0), mats, root)
    for x in (-.010, -.0034, .0034, .010):
        cylinder("Max battery indicator", (x, .124, .738), (x, .125, .738),
                 .001, mats["glass"], vertices=8, parent=root)


def _max_camera(mats, root):
    # Original Fusion 4T layout, not the differently arranged 4N / 4T XE / V2.
    gimbal_mount(mats, root, -.094, .742, .067, .679)
    box("Fusion 4T camera body", (0, -.108, .679), (.059, .040, .064),
        mats["dark"], bevel=.007, parent=root)
    box("Fusion 4T face surround", (0, -.129, .679), (.055, .003, .059),
        mats["panel"], bevel=.005, parent=root)
    box("Fusion 4T rectangular upper window", (-.014, -.131, .693),
        (.017, .002, .024), mats["glass"], bevel=.004, parent=root)
    glass_disc("Fusion 4T upper right window", (.013, -.131, .693), .010,
               (0, -1, 0), mats, root)
    glass_disc("Fusion 4T lower right lens", (.012, -.131, .664), .0115,
               (0, -1, 0), mats, root)
    glass_disc("Fusion 4T lower left lens", (-.017, -.131, .663), .0055,
               (0, -1, 0), mats, root)
    box("Fusion 4T horizontal face division", (0, -.131, .678), (.052, .001, .0018),
        mats["dark"], bevel=.0003, parent=root)


def _max_sensors(mats, root):
    accent = _colour("Autel Max warm lens surround", (.68, .16, .025))
    for side in (-1, 1):
        glass_disc("Max front obstacle eye", (side * .035, -.122, .761), .0085,
                   (0, -1, .08), mats, root, accent)
        glass_disc("Max rear obstacle eye", (side * .027, .123, .761), .007,
                   (0, 1, .08), mats, root)
        glass_disc("Max underside visual eye", (side * .020, .031, .675), .005,
                   (0, 0, -1), mats, root)
        stripe = box("Max arm orange marking", (side * .111, -.102, .7518),
                     (.078, .002, .001), accent, bevel=.0002, parent=root)
        stripe.rotation_euler.z = -side * .497
        stripe.rotation_euler.y = side * .050


def build_evomax4t(mats, root):
    """Grey first-generation EVO Max 4T with original four-window Fusion 4T."""
    _max_shell(mats, root)
    _max_camera(mats, root)
    _max_sensors(mats, root)
    return arms(mats, root, maximum=True)


def _evo_shell(mats, root):
    lower = shell("EVO II lower moulded shell", [(-.099, .027, .697, .717),
          (-.090, .044, .690, .724), (-.048, .048, .676, .730),
          (.023, .043, .669, .733), (.087, .037, .669, .733),
          (.110, .028, .678, .729)], mats["panel"], root)
    shell("EVO II low curved nose hood", [(-.111, .029, .707, .714),
          (-.108, .046, .705, .720), (-.093, .049, .706, .727),
          (-.048, .047, .713, .734), (-.002, .036, .722, .738),
          (.010, .031, .727, .739)], mats["paint"], root)
    battery = shell("EVO II raised rear battery", [(-.008, .031, .681, .734),
          (.004, .040, .677, .744), (.022, .042, .675, .748),
          (.078, .040, .676, .748), (.107, .030, .680, .741),
          (.113, .025, .687, .732)], mats["paint"], root)
    tube("EVO II hood seam", [(-.046, -.091, .710), (-.045, -.048, .718),
         (-.034, -.003, .730)], .0006, mats["seam"], root)
    tube("EVO II hood seam", [(.046, -.091, .710), (.045, -.048, .718),
         (.034, -.003, .730)], .0006, mats["seam"], root)
    # The arched black vent at the front of the raised rear battery is distinctive.
    xs = [-.032 + index * .004 for index in range(17)]
    vertices = []
    for x in xs:
        curve = math.sqrt(max(0, 1 - (x / .035) ** 2))
        vertices.extend([(x, -.009, .729 + .005 * curve), (x, -.009, .734 + .008 * curve)])
    mesh("EVO II recessed arched vent face", vertices,
         [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(len(xs) - 1)],
         mats["dark"], parent=root)
    for x in xs[1:-1]:
        curve = math.sqrt(max(0, 1 - (x / .035) ** 2))
        low, high = .729 + .005 * curve, .734 + .008 * curve
        box("EVO II fine vent divider", (x, -.0092, (low + high) / 2),
            (.0007, .0004, high - low), mats["panel"], bevel=.0001, parent=root)
    _evo_side_vents((lower, battery), mats, root)
    glass_disc("EVO II rear power button", (0, .113, .713), .006,
               (0, 1, 0), mats, root)
    box("EVO II battery indicator strip", (0, .114, .725), (.022, .002, .003),
        mats["dark"], bevel=.0007, parent=root)


def _evo_side_vents(skins, mats, root):
    """Seat fine vent markings on the evaluated, curved exterior skin."""
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    evaluated = [skin.evaluated_get(graph) for skin in skins]
    for side in (-1, 1):
        for index in range(6):
            for row, centre_z in [(0, .712), (1, .687)]:
                angle = -.28 if row == 0 else .28
                height = .017 if row == 0 else .009
                vertices = []
                for step in range(6):
                    dz = (step / 5 - .5) * height
                    for dy in (-.0012, .0012):
                        y = .018 + index * .008 + dy * math.cos(angle) - dz * math.sin(angle)
                        z = centre_z + dy * math.sin(angle) + dz * math.cos(angle)
                        hits = []
                        for skin in evaluated:
                            hit, point, _, _ = skin.ray_cast(Vector((side * .08, y, z)),
                                                            Vector((-side, 0, 0)))
                            if hit:
                                hits.append(point.copy())
                        if not hits:
                            raise ValueError("EVO II vent point missed its exterior shell")
                        point = max(hits, key=lambda location: side * location.x)
                        vertices.append((point.x + side * .00015, y, z))
                faces = [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(5)]
                if side < 0:
                    faces = [tuple(reversed(face)) for face in faces]
                vent = mesh("EVO II flush slanted side vent", vertices, faces,
                            mats["dark"], parent=root)
                solid = vent.modifiers.new("Fine vent surface thickness", "SOLIDIFY")
                solid.thickness = .0001
                solid.offset = -1


def _evo_camera(mats, root):
    gimbal_mount(mats, root, -.079, .704, .058, .674)
    box("EVO II dual camera body", (0, -.094, .674), (.053, .037, .037),
        mats["dark"], bevel=.006, parent=root)
    box("EVO II dual camera silver face", (0, -.114, .674), (.048, .003, .031),
        mats["panel"], bevel=.004, parent=root)
    box("EVO II thermal lens square surround", (-.009, -.116, .674),
        (.026, .001, .026), mats["dark"], bevel=.002, parent=root)
    glass_disc("EVO II larger left thermal lens", (-.009, -.117, .674), .0095,
               (0, -1, 0), mats, root)
    glass_disc("EVO II smaller right camera", (.016, -.116, .674), .0045,
               (0, -1, 0), mats, root)
    # The green coating is a surface reflection cue, not an emitted light.
    coating = _colour("Autel thermal glass coating", (.018, .16, .12), .13)
    sphere("EVO II thermal lens coating", (-.009, -.1202, .674),
           (.0057, .0008, .0057), coating, parent=root, segments=24, rings=12)


def _evo_sensors(mats, root):
    box("EVO II black front eyebrow", (0, -.113, .713), (.079, .003, .014),
        mats["dark"], bevel=.005, parent=root)
    for side in (-1, 1):
        glass_disc("EVO II front obstacle eye", (side * .035, -.115, .714), .0075,
                   (0, -1, 0), mats, root)
        glass_disc("EVO II low rear obstacle eye", (side * .026, .108, .682), .0065,
                   (0, 1, 0), mats, root)
        for y in (.020, .073):
            glass_disc("EVO II side obstacle eye", (side * .041, y, .736), .0052,
                       (side, 0, .1), mats, root)
            glass_disc("EVO II upper obstacle eye", (side * .017, y, .747), .0044,
                       (0, 0, 1), mats, root)
        glass_disc("EVO II lower obstacle eye", (side * .018, .036, .670), .0047,
                   (0, 0, -1), mats, root)


def build_evo2t(mats, root):
    """Stock grey EVO II Dual 640T V3 with the photographed two-lens camera."""
    _evo_shell(mats, root)
    _evo_camera(mats, root)
    _evo_sensors(mats, root)
    return arms(mats, root, maximum=False)

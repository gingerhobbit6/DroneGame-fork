"""Photo-referenced, metre-scale compact DJI drone exterior game artwork.

All builders use Blender Z up and nose -Y. Four local-Z rotor pivots export
as glTF local-Y pivots. No functional internals or modified payloads are modelled.
"""

from apache_primitives import box, cylinder, sphere, tube
from dji_compact_parts import (
    camera_face, compact_materials, gimbal_yoke, lens, pro_camera_housing,
    rotors, shell, status_lights, strut, surface_lens, surface_marker, surface_seam,
    underside, vents,
)


def _mavic_body(mats, root, thermal=False):
    body = shell("Mavic contoured monocoque exterior", [
        (-.0941, .034, .716, .015), (-.094, .035, .716, .016),
        (-.087, .040, .714, .023),
        (-.065, .047, .709, .031), (-.020, .047, .710, .034),
        (.040, .041, .715, .029), (.086, .036, .715, .024),
        (.104, .026, .715, .017),
    ], mats["paint"], root)
    shell("Mavic lower belly", [
        (-.071, .031, .688, .013), (-.049, .038, .682, .017),
        (.038, .033, .686, .019), (.087, .026, .697, .014),
    ], mats["panel"], root)
    # The battery joint follows the actual curved shell, without a floating lid.
    surface_seam(body, [(x, .028) for x in (-.036, -.028, -.018, 0, .018, .028, .036)],
                 mats["seam"], root)
    for sign in (-1, 1):
        tube("Upper casing parting seam", [
            (sign * .039, -.082, .714), (sign * .047, -.049, .714),
            (sign * .044, .018, .722), (sign * .036, .078, .718),
        ], .00035, mats["seam"], root)
        sphere("Front vision sensor pod", (sign * .035, -.0875, .721),
               (.0115, .010, .0105), mats["paint"], root)
        lens("Front vision sensor", (sign * .038, -.096, .722), .008,
             mats, root, (sign * .25, -.96, .10))
        lens("Rear vision sensor", (sign * .022, .096, .720), .006,
             mats, root, (sign * .20, .98, .08))
        surface_lens("Upward vision sensor", body, sign * .025, .079,
                     .0055, mats, root)
        box("Battery release catch", (sign * .039, .055, .715),
            (.002, .021, .009), mats["panel"], bevel=.002, parent=root)
        strut("Rear landing pad", (sign * .028, .060, .694),
              (sign * .029, .068, .651), .014, .014, mats["panel"], root)
        box("Rear foot rubber", (sign * .029, .068, .651),
            (.013, .018, .003), mats["rubber"], bevel=.001, parent=root)
    vents("Top forward intake", (0, -.067, .739), .034, .008, 12, mats, root)
    vents("Battery rear cooling slots", (0, .091, .735), .024, .013, 7, mats, root)
    underside(.019, .029, .673, mats, root)
    cylinder("Battery power button", (0, .095, .722), (0, .097, .722),
             .004, mats["panel"], vertices=24, parent=root)
    for i in range(4):
        box("Battery level indicator", ((i - 1.5) * .004, .103, .714),
            (.0018, .001, .0018), mats["glass"], bevel=.0004, parent=root)
    if thermal:
        box("Covered enterprise accessory port", (0, .008, .743),
            (.027, .026, .004), mats["panel"], bevel=.003, parent=root)
        cylinder("Enterprise rear beacon lens", (0, .076, .7365), (0, .076, .742),
                 .004, mats["glass"], vertices=20, parent=root)


def _mavic_arms(mats, root, pro=False):
    # Both rotor rows stay within the published body width and clear their sweeps.
    half_span = .1289 if pro else .125
    positions = {
        "rotor_fl": (-half_span, -.160, .72885),
        "rotor_fr": (half_span, -.160, .72885),
        "rotor_rl": (-half_span, .1545, .74885),
        "rotor_rr": (half_span, .1545, .74885),
    }
    for key, (x, y, z) in positions.items():
        front = "_f" in key
        sign = -1 if x < 0 else 1
        start = (sign * .043, -.058, .707) if front else (sign * .033, .047, .686)
        end = (x, y, z - .022)
        cylinder("Folding arm hinge exterior", (start[0] - .008, *start[1:]),
                 (start[0] + .008, *start[1:]), .013,
                 mats["panel"], vertices=24, parent=root)
        strut("Unfolded front arm" if front else "Unfolded rear arm",
              start, end, .019, .017, mats["paint"], root, taper=.76)
        sphere("Arm motor fairing", (x, y, z - .025),
               (.017, .018, .010), mats["paint"], root)
        if front:
            foot = (x, y + .019, .64765)
            strut("Front landing leg", end, foot, .012, .018, mats["paint"], root, taper=.62)
            box("Front rubber foot", (x, y + .019, .64765),
                (.012, .018, .003), mats["rubber"], bevel=.001, parent=root)
    status_lights(positions, mats, root)
    return rotors(positions, .1195, mats, root)


def _mavic_camera(variant, mats, root):
    pro, thermal = variant == "pro", variant == "thermal"
    width = .060 if pro else .051
    y, z = -.105, .679
    if pro:
        pro_camera_housing(y, z, mats, root)
    else:
        box("Camera outer casing", (0, y, z), (width, .036, .052),
            mats["dark"], bevel=.008, parent=root)
    gimbal_yoke(width, y + .004, z + .004, mats, root)
    front_y = y - .019
    if not pro:
        camera_face("Camera module", (0, front_y, z), width - .004, .049, mats, root)
    if pro:
        # Pro: two smaller upper cameras over the larger lower main camera.
        for x in (-.0135, .0135):
            lens("Upper Pro camera", (x, front_y - .003, z + .013), .0095, mats, root)
        camera_face("Lower main camera surround", (0, front_y - .003, z - .010),
                    .029, .024, mats, root)
        lens("Large Hasselblad camera", (0, front_y - .006, z - .010), .0105, mats, root)
    elif thermal:
        # 3T differs visibly from both the dual Mavic 3 and triple Pro module.
        box("Upper telephoto window", (.003, front_y - .003, z + .014),
            (.030, .002, .012), mats["glass"], bevel=.002, parent=root)
        lens("Upper telephoto aperture", (.005, front_y - .004, z + .014), .0047, mats, root)
        lens("Lower wide camera", (-.012, front_y - .003, z - .009), .0085, mats, root)
        lens("Lower thermal window", (.011, front_y - .003, z - .009), .011, mats, root)
    else:
        box("Upper telephoto window", (0, front_y - .003, z + .014),
            (.026, .002, .011), mats["glass"], bevel=.0018, parent=root)
        lens("Mavic telephoto aperture", (.003, front_y - .004, z + .014), .0048, mats, root)
        camera_face("Main camera surround", (0, front_y - .003, z - .009),
                    .029, .025, mats, root)
        lens("Mavic main camera", (0, front_y - .006, z - .009), .0104, mats, root)
    vents("Camera upper cooling fins", (0, y, z + .0255), width * .7, .020, 10, mats, root)


def build_mavic3(mats, root):
    mats = compact_materials(mats)
    _mavic_body(mats, root)
    _mavic_camera("dual", mats, root)
    return _mavic_arms(mats, root)


def build_mavic3t(mats, root):
    mats = compact_materials(mats)
    _mavic_body(mats, root, thermal=True)
    _mavic_camera("thermal", mats, root)
    return _mavic_arms(mats, root)


def build_mavic3pro(mats, root):
    mats = compact_materials(mats)
    _mavic_body(mats, root)
    _mavic_camera("pro", mats, root)
    return _mavic_arms(mats, root, pro=True)


def _mini_body(mats, root):
    body = shell("Mini light moulded shell", [
        (-.0671, .023, .715, .013), (-.067, .024, .715, .014),
        (-.060, .032, .714, .019),
        (-.035, .034, .708, .029), (.015, .032, .711, .027),
        (.051, .029, .713, .022), (.067, .021, .713, .015),
    ], mats["paint"], root)
    shell("Mini lower shell", [
        (-.039, .022, .692, .016), (.005, .029, .687, .017),
        (.050, .024, .697, .014),
    ], mats["panel"], root)
    for sign in (-1, 1):
        sphere("Mini prominent front sensor pod", (sign * .029, -.059, .720),
               (.012, .017, .013), mats["paint"], root)
        lens("Mini front vision eye", (sign * .030, -.073, .722), .0084,
             mats, root, (sign * .19, -.98, .04))
        surface_lens("Mini upward rear vision eye", body, sign * .023, -.024,
                     .0056, mats, root)
        tube("Mini shell joint", [(sign * .031, -.048, .705),
                                   (sign * .033, .005, .710),
                                   (sign * .027, .054, .710)],
             .0003, mats["seam"], root)
        strut("Mini integrated rear landing pad", (sign * .024, .043, .704),
              (sign * .024, .048, .668), .010, .014, mats["panel"], root)
    vents("Mini rear cooling intake", (0, .049, .7325), .024, .013, 5, mats, root)
    underside(.013, .008, .674, mats, root)
    for x in (-.014, .014):
        box("Mini battery catch", (x, .063, .714),
            (.015, .004, .006), mats["panel"], bevel=.0015, parent=root)
    for i in range(4):
        surface_marker("Mini battery indicator", body, (i - 1.5) * .003, .045,
                       .0014, .003, mats["glass"], root)


def _mini_camera(mats, root):
    box("Mini single camera casing", (0, -.068, .679), (.029, .027, .027),
        mats["dark"], bevel=.006, parent=root)
    gimbal_yoke(.029, -.062, .678, mats, root, mini=True)
    camera_face("Mini camera surround", (0, -.083, .679), .026, .024, mats, root)
    lens("Mini camera aperture", (.002, -.086, .679), .0085, mats, root)
    cylinder("Mini lower gimbal cover", (0, -.061, .660), (0, -.061, .670),
             .010, mats["dark"], vertices=24, parent=root)


def build_mini4pro(mats, root):
    mats = compact_materials(mats)
    _mini_body(mats, root)
    _mini_camera(mats, root)
    positions = {
        "rotor_fl": (-.1103, -.0728, .719),
        "rotor_fr": (.1103, -.0728, .719),
        "rotor_rl": (-.095, .0728, .743),
        "rotor_rr": (.095, .0728, .743),
    }
    for key, (x, y, z) in positions.items():
        sign = -1 if x < 0 else 1
        front = "_f" in key
        start = (sign * .029, -.035, .695) if front else (sign * .026, .039, .699)
        end = (x, y, z - .021)
        cylinder("Mini arm hinge cap", (start[0] - .006, *start[1:]),
                 (start[0] + .006, *start[1:]), .010,
                 mats["panel"], vertices=24, parent=root)
        strut("Mini swept unfolded arm", start, end, .013, .012, mats["paint"], root)
        sphere("Mini motor fairing", (x, y, z - .022),
               (.012, .012, .008), mats["paint"], root)
        if front:
            foot = (x, y + .011, .648)
            strut("Mini forward landing leg", end, foot, .011, .014, mats["paint"], root, taper=.62)
            box("Mini front foot", (x, y + .011, .648),
                (.009, .012, .002), mats["rubber"], bevel=.001, parent=root)
    status_lights(positions, mats, root, mini=True)
    return rotors(positions, .0762, mats, root, mini=True)

"""Original Sky Sabre/Land Ceptor launcher-truck exterior game artwork.

Photographed MAN/RMMV HX77-family 8x8, with a static raised eight-canister rack.
The game does not identify a chassis. Scale and obscured details are approximate.
Metres, nose -Y, Z up, tyres on Z=0. No internal or working launcher mechanism.
"""

from apache_primitives import box, cylinder, sphere, tube
from skysabre_parts import cabinet, ladder, road_wheel, side_solid, surface


def _cab(mats, root):
    outline = [(-4.63, 1.52), (-4.63, 2.21), (-4.50, 3.20),
               (-4.37, 3.32), (-2.58, 3.32), (-2.48, 3.20),
               (-2.48, 1.72), (-2.80, 1.51)]
    side_solid("HX cab outer shell", outline, 0, 2.34, mats["paint"], root, .035)
    # Close the visible space beneath the cab without exposing an interior.
    side_solid("Closed dark under-cab exterior cover",
               [(-4.53, 1.80), (-2.49, 1.80), (-2.49, 1.08),
                (-4.28, 1.08), (-4.53, 1.27)],
               0, 1.70, mats["dark"], root, .02)
    box("Cab roof raised cover", (0, -3.42, 3.37), (2.17, 1.58, .14),
        mats["panel"], bevel=.045, parent=root)
    box("Cab shallow upper roof fitting", (.55, -2.94, 3.48), (.53, .54, .12),
        mats["paint"], bevel=.035, parent=root)
    for side in (-1, 1):
        a, b = sorted((side * .055, side * 1.065))
        outer = [(a, -4.648, 2.30), (b, -4.648, 2.30),
                 (b, -4.531, 3.12), (a, -4.531, 3.12)]
        surface("Split windscreen rubber surround", outer, mats["rubber"], root)
        glass = [(a + .035, -4.652, 2.335), (b - .035, -4.652, 2.335),
                 (b - .035, -4.542, 3.08), (a + .035, -4.542, 3.08)]
        surface("Opaque blue-grey windscreen", glass, mats["glass"], root)
        x = side * 1.176
        side_solid("Cab door parting outline", [(-4.50, 1.66), (-4.47, 3.17),
                   (-2.70, 3.17), (-2.70, 1.80), (-3.08, 1.57)],
                   x, .012, mats["seam"], root, .008)
        side_solid("Cab painted door", [(-4.46, 1.69), (-4.43, 3.13),
                   (-2.75, 3.13), (-2.75, 1.83), (-3.09, 1.61)],
                   x + side * .009, .012, mats["paint"], root, .015)
        window = [(-4.37, 2.30), (-4.29, 3.08), (-2.84, 3.08), (-2.84, 2.30)]
        side_solid("Door window rubber", window, x + side * .019, .010,
                   mats["rubber"], root, .018)
        side_solid("Door window glass", [(-4.32, 2.345), (-4.25, 3.035),
                   (-2.89, 3.035), (-2.89, 2.345)],
                   x + side * .026, .006, mats["glass"], root, .015)
        box("Door sliding-window divider", (x + side * .032, -3.52, 2.69),
            (.017, .022, .71), mats["rubber"], bevel=.003, parent=root)
        box("Cab door handle", (x + side * .042, -3.08, 2.07), (.05, .22, .048),
            mats["dark"], bevel=.012, parent=root)
        for z in (1.88, 2.22):
            box("Cab door hinge", (x + side * .039, -4.39, z), (.047, .075, .07),
                mats["panel"], bevel=.008, parent=root)
        tube("Mirror upper arm", [(side * 1.13, -4.32, 3.08),
             (side * 1.55, -4.51, 3.11), (side * 1.61, -4.64, 2.99)],
             .022, mats["dark"], parent=root)
        tube("Mirror lower arm", [(side * 1.15, -4.47, 2.34),
             (side * 1.61, -4.60, 2.34), (side * 1.61, -4.64, 2.98)],
             .018, mats["dark"], parent=root)
        box("Tall mirror black housing", (side * 1.61, -4.64, 2.65), (.19, .10, .52),
            mats["dark"], bevel=.035, parent=root)
        box("Mirror reflecting face", (side * 1.61, -4.582, 2.65), (.155, .008, .45),
            mats["glass"], bevel=.025, parent=root)
        tube("Windshield wiper", [(side * .14, -4.675, 2.29),
             (side * .40, -4.625, 2.57), (side * .72, -4.603, 2.72)],
             .012, mats["dark"], parent=root)
        tube("Windshield wiper blade", [(side * .42, -4.647, 2.43),
             (side * .76, -4.568, 2.94)], .014, mats["rubber"], parent=root)
        for yy, zz in ((-4.24, .83), (-4.08, 1.13)):
            box("Cab access step", (side * 1.20, yy, zz), (.28, .46, .07),
                mats["dark"], bevel=.012, parent=root)
            for j in range(4):
                box("Step grip strip", (side * 1.20, yy - .15 + .1 * j, zz + .04),
                    (.24, .018, .008), mats["metal"], bevel=.002, parent=root)
    _front(mats, root)


def _front(mats, root):
    box("Cab front lower panel", (0, -4.655, 1.94), (2.30, .035, .49),
        mats["panel"], bevel=.025, parent=root)
    box("Front narrow grille recess", (0, -4.681, 1.66), (1.62, .024, .13),
        mats["dark"], bevel=.012, parent=root)
    for i in range(12):
        box("Grille vertical rib", (-.72 + i * .13, -4.699, 1.66), (.025, .018, .105),
            mats["panel"], bevel=.003, parent=root)
    box("Front bumper beam", (0, -4.79, 1.29), (2.48, .25, .19),
        mats["panel"], bevel=.025, parent=root)
    side_solid("Sloped lower bumper apron", [(-4.87, 1.22), (-4.76, 1.01),
               (-4.37, .81), (-4.29, .94)], 0, 2.1, mats["paint"], root, .02)
    box("Plain dark front number panel", (0, -4.807, 1.43), (.52, .018, .13),
        mats["dark"], bevel=.008, parent=root)
    for side in (-1, 1):
        box("Front lamp black surround", (side * 1.00, -4.692, 1.61), (.29, .065, .31),
            mats["rubber"], bevel=.022, parent=root)
        box("Rectangular headlamp", (side * .973, -4.730, 1.57), (.18, .016, .16),
            mats["lamp"], bevel=.018, parent=root)
        box("Amber indicator", (side * 1.035, -4.732, 1.73), (.20, .018, .065),
            mats["amber"], bevel=.01, parent=root)
        tube("Front tow loop silhouette", [(side * .72, -4.92, 1.26),
             (side * .72, -5.00, 1.12), (side * .72, -4.85, 1.08),
             (side * .72, -4.80, 1.24)], .032, mats["dark"], parent=root)


def _chassis(mats, root):
    for side in (-1, 1):
        box("Long chassis outer rail", (side * .61, 0, 1.00), (.18, 9.05, .25),
            mats["dark"], bevel=.02, parent=root)
    for y in (-3.40, -1.78, 1.92, 3.48):
        cylinder("Closed axle silhouette", (-1.12, y, .63), (1.12, y, .63),
                 .105, mats["dark"], vertices=16, parent=root)
        sphere("Closed axle centre cover", (0, y, .63), (.24, .20, .18),
               mats["dark"], parent=root, segments=16, rings=8)
        for side in (-1, 1):
            outer = [(y - .73, .92), (y - .61, 1.30), (y - .39, 1.40),
                     (y + .40, 1.40), (y + .64, 1.19), (y + .73, .90)]
            inner = [(yy, zz - .09) for yy, zz in reversed(outer)]
            side_solid("Angular wheel mudguard", outer + inner, side * 1.12, .43,
                       mats["panel"], root, .012)
    box("Launcher pallet closed floor", (0, 1.18, 1.47), (2.43, 7.10, .18),
        mats["panel"], bevel=.02, parent=root)
    for side in (-1, 1):
        cabinet("Low side stowage locker", (side * .99, .01, .98),
                (.44, 1.65, .63), mats, root, side)
        box("Side platform rail", (side * 1.20, .15, 1.55), (.06, 3.37, .13),
            mats["paint"], bevel=.01, parent=root)
        box("Rear mudflap", (side * 1.10, 4.24, .71), (.46, .035, .57),
            mats["rubber"], bevel=.008, parent=root)
        for y in (-1.15, 4.50):
            box("Fixed display stabiliser post", (side * 1.44, y, .92), (.13, .15, 1.71),
                mats["panel"], bevel=.018, parent=root)
            box("Stabiliser outer bracket", (side * 1.30, y, 1.37), (.35, .24, .23),
                mats["paint"], bevel=.018, parent=root)
            cylinder("Closed stabiliser ground pad", (side * 1.44, y, 0),
                     (side * 1.44, y, .09), .20, mats["dark"], vertices=24, parent=root)
    box("Rear bumper", (0, 4.69, .95), (2.36, .17, .15),
        mats["panel"], bevel=.025, parent=root)
    for side in (-1, 1):
        box("Rear lamp housing", (side * .93, 4.79, 1.20), (.39, .10, .17),
            mats["dark"], bevel=.015, parent=root)
        box("Rear red lamp", (side * 1.01, 4.848, 1.20), (.16, .015, .12),
            mats["marking_red"], bevel=.012, parent=root)
        box("Rear amber lamp", (side * .82, 4.848, 1.20), (.10, .015, .12),
            mats["amber"], bevel=.01, parent=root)


def _platform(mats, root):
    cabinet("Tall box behind cab", (0, -1.95, 2.38), (2.13, .65, 1.65),
            mats, root, louvres=True)
    cabinet("Opposite tall-box panel", (-1.057, -1.95, 2.38), (.024, .59, 1.53),
            mats, root, side=-1, louvres=True)
    cabinet("Platform closed equipment enclosure", (0, -.58, 1.98), (1.53, 1.01, .83),
            mats, root)
    cabinet("Rear platform closed equipment box", (0, 1.32, 1.88), (1.64, .71, .59),
            mats, root)
    for side, top in ((-1, 5.70), (1, 6.45)):
        x, y = side * .76, -.92
        cylinder("Slim exterior mast lower cover", (x, y, 1.67), (x, y, 3.52),
                 .10, mats["panel"], vertices=20, parent=root)
        cylinder("Slim exterior mast upper cover", (x, y, 3.50), (x, y, top - .22),
                 .054, mats["metal"], vertices=20, parent=root)
        cylinder("Closed rounded mast cap", (x, y, top - .25), (x, y, top),
                 .15, mats["paint"], vertices=28, radius2=.12, parent=root)
        tube("Mast external dark cable silhouette", [(x - .11, y, 2.45),
             (x - .09, y, 3.60), (x - .08, y, top - .24)], .014, mats["rubber"], root)
    for side in (-1, 1):
        tube("Platform handrail", [(side * 1.16, -.93, 1.60),
             (side * 1.16, -.93, 2.47), (side * 1.16, .36, 2.47),
             (side * 1.16, .36, 1.60)], .022, mats["panel"], root)
    ladder("Side access ladder", 1.33, .68, .20, 1.71, mats["panel"], root)


def _sealed_canisters(mats, root):
    # Two rows of four external containers. All ends stay closed, with no contents.
    for row, y in enumerate((3.61, 4.05), 1):
        for column, x in enumerate((-.66, -.22, .22, .66), 1):
            name = f"Sealed external canister {row}-{column}"
            obj = box(name, (x, y, 3.57), (.37, .37, 3.80),
                      mats["paint"], bevel=.025, parent=root)
            obj["sealed_exterior"] = True
            for z in (1.72, 5.43):
                box(name + " closed end cap", (x, y, z), (.406, .406, .08),
                    mats["panel"], bevel=.018, parent=root)
            for z in (2.28, 4.72):
                box(name + " shallow external collar", (x, y, z), (.385, .385, .052),
                    mats["panel"], bevel=.012, parent=root)
            for side in (-1, 1):
                box(name + " exterior edge strip", (x + side * .157, y + .192, 3.58),
                    (.025, .015, 3.55), mats["panel"], bevel=.004, parent=root)
    for side in (-1, 1):
        # Photographs show a narrow exterior frame, not a continuous side panel.
        for y in (3.49, 4.15):
            box("Rack outer upright", (side * 1.005, y, 3.61), (.13, .12, 4.10),
                mats["panel"], bevel=.018, parent=root)
        for z in (1.62, 2.70, 4.25, 5.61):
            box("Rack outer fixed cross-tie", (side * 1.005, 3.82, z), (.13, .78, .10),
                mats["panel"], bevel=.014, parent=root)
        cylinder("Static display cradle brace", (side * .83, 1.29, 1.65),
                 (side * .83, 3.43, 4.14), .065, mats["panel"], vertices=20, parent=root)
        box("Closed cradle foot cover", (side * .90, 3.81, 1.59), (.32, 1.08, .27),
            mats["dark"], bevel=.028, parent=root)
    for z in (1.62, 2.70, 4.25, 5.61):
        box("Rack cross member", (0, 4.30, z), (2.13, .12, .13),
            mats["panel"], bevel=.012, parent=root)


def build_skysabre(mats, root):
    """Build the chosen photographed exterior and return eight wheel pivots."""
    mats = dict(mats)
    mats["lamp"] = mats["glass"].copy()
    mats["lamp"].name = "Sky Sabre pale headlamp glass"
    mats["lamp"].diffuse_color = (.55, .62, .62, 1)
    shader = mats["lamp"].node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (.55, .62, .62, 1)
    shader.inputs["Metallic"].default_value = .15
    mats["amber"] = mats["warning"].copy()
    mats["amber"].name = "Sky Sabre amber lamp lens"
    mats["amber"].diffuse_color = (.58, .18, .018, 1)
    mats["amber"].node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (.58, .18, .018, 1)
    _chassis(mats, root)
    _cab(mats, root)
    _platform(mats, root)
    _sealed_canisters(mats, root)
    wheels = {}
    for axle, y in enumerate((-3.40, -1.78, 1.92, 3.48), 1):
        for side, suffix in ((-1, "l"), (1, "r")):
            name = f"wheel_{axle}{suffix}"
            wheels[name] = road_wheel(name, side, y, mats, root)
    return wheels

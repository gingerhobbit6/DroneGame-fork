"""Four representative, static equipment assemblies on the frozen Hilux base.

The equipment exterior is photograph-led; these specific carrier combinations
are game compositions, not verified fielded Hilux installations.
"""

from apache_primitives import box, cylinder
from hilux_merops import merops_assembly
from hilux_mount_parts import closed_case, group, l7a2, l111a1, optic, side_panel
from hilux_vehicle import build_hilux


def _pedestal(mats, root, height, heavy=False):
    box("Representative closed bed mounting plinth", (0, 1.63, .851),
        (.80 if heavy else .64, .72 if heavy else .62, .082), mats["panel"], .025, root)
    cylinder("Fixed pedestal outer shell", (0, 1.63, .89), (0, 1.63, height - .13),
             .082 if heavy else .062, mats["dark"], vertices=28, parent=root)
    cylinder("Pedestal top collar", (0, 1.63, height - .18), (0, 1.63, height - .105),
             .12 if heavy else .09, mats["panel"], vertices=28, parent=root)
    box("Fixed visual cradle", (0, 1.63, height - .085),
        (.22 if heavy else .15, .24, .06), mats["dark"], .012, root)
    for side in (-1, 1):
        box("Closed cradle cheek", (side * (.098 if heavy else .059), 1.63, height - .045),
            (.025, .15, .12), mats["panel"], .008, root)


def build_gun_s(mats, root):
    """L7A2 silhouette on a representative fixed Hilux bed pedestal."""
    moving = build_hilux(mats, root)
    _pedestal(mats, root, 2.00)
    equipment = group("Fixed L7A2 exterior", root, (0, 1.63, 2.00))
    l7a2(mats, equipment)
    closed_case("L7A2 closed equipment box", (-.265, 1.65, 1.88), (.26, .32, .24), mats, root)
    box("L7A2 box support silhouette", (-.23, 1.65, 1.7375), (.39, .36, .045),
        mats["dark"], .009, root)
    return moving


def build_gun_50(mats, root):
    """L111A1 silhouette on a representative fixed Hilux bed pedestal."""
    moving = build_hilux(mats, root)
    _pedestal(mats, root, 2.14, heavy=True)
    equipment = group("Fixed L111A1 exterior", root, (0, 1.63, 2.14))
    l111a1(mats, equipment)
    closed_case("L111A1 closed equipment box", (-.32, 1.72, 1.99), (.31, .42, .31), mats, root)
    box("L111A1 box support silhouette", (-.27, 1.72, 1.82), (.47, .46, .05),
        mats["dark"], .010, root)
    return moving


def _rws(mats, root):
    cylinder("Generic RWS closed base ring", (0, 0, 0), (0, 0, .12),
             .28, mats["panel"], vertices=40, parent=root)
    box("Generic RWS lower frame", (0, .02, .18), (.78, .53, .15), mats["paint"], .035, root)
    for side in (-1, 1):
        box("Generic RWS covered upright", (side * .24, .05, .45),
            (.10, .38, .48), mats["paint"], .018, root)
        side_panel("Generic RWS side shield", side * .38,
                   [(-.28, .26), (-.30, .78), (-.15, .98), (.23, .88), (.30, .25)],
                   .035, mats["paint"], root)
        cylinder("Generic RWS static side cover", (side * .40, .04, .42),
                 (side * .43, .04, .42), .105, mats["panel"], vertices=28, parent=root)
    closed_case("Generic RWS closed side case", (.54, .04, .49), (.26, .48, .55), mats, root)
    box("Generic RWS covered upper connection", (.25, .16, .84),
        (.51, .18, .10), mats["dark"], .035, root)
    weapon = group("Generic RWS fixed heavy-gun silhouette", root, (0, .04, .77))
    l111a1(mats, weapon)
    box("Generic RWS central optical pod", (0, -.24, .48), (.29, .20, .30),
        mats["panel"], .055, root)
    optic("Generic RWS large lower optical face", 0, -.347, .48, .128, mats, root)
    box("Generic RWS left optical pod", (-.245, -.29, .73), (.15, .18, .31),
        mats["dark"], .026, root)
    optic("Generic RWS upper left optical face", -.245, -.385, .796, .049, mats, root)
    optic("Generic RWS lower left optical face", -.245, -.385, .665, .035, mats, root)
    box("Generic RWS right optical pod", (.20, -.28, .72), (.16, .18, .22),
        mats["panel"], .045, root)
    optic("Generic RWS upper right optical face", .20, -.378, .76, .067, mats, root)
    optic("Generic RWS lower right optical face", .20, -.378, .666, .029, mats, root)


def build_gun_hmg(mats, root):
    """Generic static 12.7 mm RWS using photograph-led RS4 exterior cues."""
    moving = build_hilux(mats, root)
    box("RWS representative closed bed plinth", (0, 1.55, .855), (.91, .80, .09),
        mats["panel"], .028, root)
    cylinder("RWS representative closed pedestal", (0, 1.55, .90), (0, 1.55, 1.42),
             .20, mats["paint"], vertices=32, parent=root)
    equipment = group("Fixed generic 12.7 mm station", root, (0, 1.55, 1.42))
    _rws(mats, equipment)
    return moving


def build_interceptor_l(mats, root):
    """White AS3/Merops exterior on a representative static Hilux carrier."""
    moving = build_hilux(mats, root)
    merops_assembly(mats, root)
    return moving

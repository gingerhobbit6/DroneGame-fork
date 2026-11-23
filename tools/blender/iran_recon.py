"""Mohajer-6 and single-fin Ababil-2 original exterior game visual studies.

Reference selection and artistic uncertainty: output/drones/iran-recon-research.md.
Metres, nose -Y, Z up. No functional internals or weapon payloads are included.
"""

from apache_primitives import box, cylinder, sphere, tube
from china_recon_parts import panel, propeller, shell, wing
from iran_recon_parts import (ababil_wing_flash, fin_flash, mohajer_vent,
                              round_seam, striped_shell, tyre, wedge_pod)


def _mohajer_gear(mats, root):
    for side in (-1, 1):
        panel('Mohajer flat splayed main landing leg', [
            (side * .34, .18, .99), (side * .47, .43, .99),
            (side * .99, .66, .27), (side * .87, .40, .27)],
            (0, 1, 0), .055, mats['paint'], root, .012)
        tyre('Mohajer main wheel', side * .99, .55, .235, .235, .13, mats, root)
    cylinder('Mohajer nose landing strut', (0, -1.90, .99), (0, -1.90, .30),
             .030, mats['metal'], vertices=24, parent=root)
    for x in (-.066, .066):
        panel('Mohajer nose wheel fork', [(x, -1.97, .34), (x, -1.87, .34),
              (x, -1.82, .16), (x, -1.91, .16)], (1, 0, 0), .020,
              mats['panel'], root, .005)
    tyre('Mohajer nose wheel', 0, -1.88, .16, .16, .10, mats, root)


def build_mohajer6(mats, root):
    """Cream Mohajer-6, distinct slab pod, H-tail and empty wing pylons."""
    wedge_pod('Mohajer angular fuselage', [
        (-2.81, .018, 1.02, 1.09), (-2.62, .16, .98, 1.18),
        (-2.15, .28, .96, 1.32), (-1.38, .36, .93, 1.53),
        (-.48, .40, .91, 1.64), (.30, .38, .89, 1.61),
        (.70, .31, .98, 1.54), (.98, .19, 1.09, 1.43)], mats['paint'], root)
    shell('Mohajer lower engine fairing', [
        (-.12, .28, 1.07, .20), (.40, .34, 1.06, .30),
        (.83, .25, 1.15, .25), (1.04, .15, 1.24, .16)], mats['paint'], root)
    for side in (-1, 1):
        wing('Mohajer high straight tapered main wing', [
            (side * x, y, chord, z, thick) for x, y, chord, z, thick in
            [(0, -.61, 1.25, 1.57, .16), (.52, -.61, 1.25, 1.57, .16),
             (1.4, -.58, 1.18, 1.57, .14), (4.75, -.38, .76, 1.61, .08),
             (5.0, -.29, .61, 1.61, .025)]], mats['paint'], root)
        cylinder('Mohajer straight tail boom', (side * 1.15, -.48, 1.50),
                 (side * 1.15, 2.69, 1.49), .085, mats['paint'],
                 vertices=28, radius2=.047, parent=root)
        cylinder('Mohajer wing boom root fairing', (side * 1.15, -.57, 1.50),
                 (side * 1.15, .08, 1.50), .11, mats['paint'],
                 vertices=28, radius2=.085, parent=root)
        panel('Mohajer tall vertical fin', [(side * 1.15, 1.79, 1.50),
              (side * 1.15, 2.18, 2.30), (side * 1.15, 2.72, 2.30),
              (side * 1.15, 2.84, 1.48)], (1, 0, 0), .042,
              mats['paint'], root, .009)
        panel('Mohajer empty wing pylon', [(side * 1.68, -.32, 1.55),
              (side * 1.68, .42, 1.55), (side * 1.68, .26, 1.12),
              (side * 1.68, -.13, 1.12)], (1, 0, 0), .08,
              mats['panel'], root, .008)
        tube('Mohajer outer aileron gap', [(side * 2.9, .36, 1.64),
              (side * 4.78, .21, 1.645)], .002, mats['seam'], parent=root)
        mohajer_vent(side, mats, root)
    wing('Mohajer high linking horizontal tail', [
        (-1.23, 2.10, .64, 2.31, .045), (0, 2.10, .64, 2.31, .045),
        (1.23, 2.10, .64, 2.31, .045)], mats['paint'], root)
    _mohajer_gear(mats, root)
    cylinder('Mohajer optical fairing collar', (0, -2.26, .88), (0, -2.26, .99),
             .105, mats['panel'], vertices=24, parent=root)
    sphere('Mohajer small chin optical turret', (0, -2.26, .79), (.16, .16, .15),
           mats['panel'], parent=root)
    sphere('Mohajer front optical window', (0, -2.402, .79), (.095, .022, .085),
           mats['lens'], parent=root)
    box('Mohajer dark dorsal engine inlet', (0, .58, 1.568), (.22, .24, .025),
        mats['dark'], bevel=.018, parent=root)
    cylinder('Mohajer rear spinner', (0, 1.02, 1.25), (0, 1.31, 1.25),
             .11, mats['panel'], vertices=32, radius2=.015, parent=root)
    return {'propeller': propeller('propeller', (0, 1.15, 1.25), .61,
                                   mats['dark'], root, blades=3, phase=.30)}


def _ababil_livery(mats, root):
    # Original geometric approximation of the Kish red-and-white display scheme.
    for y in (-.62, .05):
        round_seam('Ababil visible body joint', y, .178, .90, .177,
                   mats['seam'], root)
    for side in (-1, 1):
        fin_flash('Ababil upper red fin triangle', side,
                  [(.48, 1.16), (1.20, 1.31), (1.16, 1.65)], mats['marking_red'], root)
        fin_flash('Ababil lower red fin triangle', side,
                  [(.48, 1.13), (1.23, 1.10), (1.21, 1.26)], mats['marking_red'], root)
        ababil_wing_flash(side, mats['marking_red'], root)


def build_ababil2(mats, root):
    """Single-fin red/white Ababil-2 exhibition exterior, not Ababil-3 or -T."""
    striped_shell('Ababil long cylindrical body', [
        (-1.48, .008, .90, .010), (-1.40, .090, .90, .095),
        (-1.22, .154, .90, .156), (-.95, .175, .90, .175),
        (-.50, .177, .90, .177), (.25, .177, .90, .177),
        (.90, .166, .90, .167), (1.08, .145, .90, .146),
        (1.105, .145, .90, .146)], mats, root)
    for side in (-1, 1):
        wing('Ababil swept aft main wing', [
            (side * x, y, chord, z, thick) for x, y, chord, z, thick in
            [(.08, .14, 1.12, .90, .06), (.23, .20, 1.06, .90, .06),
             (1.56, .74, .51, .90, .045), (1.625, .80, .44, .90, .025)]],
            mats['paint'], root)
        wing('Ababil small forward canard', [
            (side * x, y, chord, z, thick) for x, y, chord, z, thick in
            [(.05, -1.10, .35, .93, .035), (.48, -.93, .23, .93, .025),
             (.62, -.88, .16, .93, .014)]], mats['paint'], root)
        tube('Ababil aft wing control gap', [(side * .47, 1.12, .921),
              (side * 1.55, 1.13, .918)], .0014, mats['seam'], parent=root)
    panel('Ababil single central swept fin', [(0, .30, 1.02),
          (0, .77, 1.78), (0, 1.17, 1.78), (0, 1.27, 1.01)],
          (1, 0, 0), .036, mats['paint'], root, .005)
    _ababil_livery(mats, root)
    cylinder('Ababil rear engine exterior', (0, 1.07, .90), (0, 1.39, .90),
             .102, mats['metal'], vertices=32, radius2=.073, parent=root)
    cylinder('Ababil visible propeller shaft cap', (0, 1.38, .90), (0, 1.42, .90),
             .025, mats['metal'], vertices=20, parent=root)
    for side in (-1, 1):
        box('Ababil closed external cylinder cover', (side * .13, 1.22, .91),
            (.15, .18, .17), mats['dark'], bevel=.024, parent=root)
        for i in range(5):
            box('Ababil cosmetic cooling ridge', (side * .13, 1.148 + i * .033, .91),
                (.16, .009, .18), mats['metal'], bevel=.005, parent=root)
    return {'propeller': propeller('propeller', (0, 1.415, .90), .35,
                                   mats['dark'], root, phase=.38)}

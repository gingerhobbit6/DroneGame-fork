"""Parked DroneHunter F700 study on an explicitly representative utility trailer.

The carrier pairing and mount are artistic. This is a closed cosmetic exterior,
with static aircraft rotors and two X-axis trailer-wheel display pivots.
"""

import math

import bpy

from apache_primitives import box, cylinder, mesh, tube
from dronehunter_parts import (
    beam, flat_cylinder, material, mudguard, parked_f700, trailer_wheel,
)


def _trailer_chassis(mats, silver, root):
    # A P8e-sized low-sided carrier, not a claimed Fortem transport product.
    box('Closed trailer underframe', (0, 0, .381), (1.45, 2.51, .10),
        silver, bevel=.016, parent=root)
    cylinder('Closed axle exterior', (-.84, .16, .265), (.84, .16, .265),
             .043, mats['metal'], parent=root, vertices=20)
    box('Dark sealed trailer deck', (0, 0, .446), (1.435, 2.49, .028),
        mats['dark'], bevel=.003, parent=root)
    box('Parked aircraft landing mat', (0, .15, .464), (.90, 1.10, .008),
        mats['rubber'], bevel=.008, parent=root)
    for side in (-1, 1):
        x = side * .735
        box('Galvanised trailer side', (x, 0, .601), (.026, 2.51, .29),
            silver, bevel=.004, parent=root)
        box('Side folded top rail', (x, 0, .753), (.047, 2.54, .029),
            silver, bevel=.004, parent=root)
        box('Lower edge rail', (x, 0, .455), (.040, 2.54, .035),
            silver, bevel=.003, parent=root)
        for y in (-1.22, -.60, .60, 1.22):
            box('Side exterior upright', (side * .754, y, .602), (.018, .032, .29),
                silver, bevel=.003, parent=root)
            for z in (.486, .725):
                flat_cylinder('Side panel rivet', (side * .761, y, z),
                              (side * .767, y, z), .007, mats['metal'], root, vertices=12)
        for y in (-.91, .91):
            flat_cylinder('Amber side reflector backing', (side * .749, y, .59),
                          (side * .761, y, .59), .028, mats['dark'], root)
            flat_cylinder('Amber side reflector', (side * .761, y, .59),
                          (side * .765, y, .59), .024, mats['warning'], root)
        mudguard(side, mats['rubber'], root)
        box('Rear wheel mudflap', (side * .853, .487, .235), (.224, .018, .24),
            mats['rubber'], bevel=.002, parent=root)
    for y in (-1.255, 1.255):
        box('Closed low end board', (0, y, .603), (1.45, .026, .294),
            silver, bevel=.004, parent=root)
        box('End board top rail', (0, y, .753), (1.50, .043, .029),
            silver, bevel=.004, parent=root)
    # Visible short tailboard hinges and lights; no high loading ramp blocks the drone.
    for x in (-.48, .48):
        cylinder('Tailboard hinge barrel', (x - .065, 1.28, .47),
                 (x + .065, 1.28, .47), .014, silver, parent=root)
        box('Rear lamp rubber surround', (x, 1.287, .397), (.175, .034, .085),
            mats['dark'], bevel=.012, parent=root)
        box('Rear red lamp', (x, 1.308, .397), (.137, .012, .059),
            mats['marking_red'], bevel=.008, parent=root)
    box('Blank rear plate', (0, 1.28, .390), (.33, .012, .073),
        mats['panel'], bevel=.004, parent=root)
    for side in (-1, 1):
        x = side * .66
        box('Tailboard latch plate', (x, 1.278, .68), (.033, .020, .095),
            silver, bevel=.003, parent=root)
        cylinder('Tailboard latch handle', (x, 1.294, .674),
                 (x, 1.294, .730), .007, mats['metal'], parent=root)
    # Exterior tow tongue, coupler and lowered parking prop.
    beam('Closed centre tow tongue', (0, -1.16, .363), (0, -2.10, .416),
         .10, .075, silver, root)
    for side in (-1, 1):
        beam('Short tongue brace', (side * .45, -1.16, .370), (0, -1.70, .39),
             .046, .043, silver, root)
    box('Closed tow coupling housing', (0, -2.165, .427), (.115, .245, .084),
        silver, bevel=.025, parent=root)
    box('Coupling latch base', (0, -2.14, .476), (.053, .092, .020),
        mats['metal'], bevel=.006, parent=root)
    beam('Coupling latch handle', (0, -2.18, .482), (0, -2.095, .546),
         .033, .016, silver, root)
    cylinder('Lowered parking prop', (.105, -1.86, .018), (.105, -1.86, .446),
             .017, silver, parent=root)
    box('Parking prop foot', (.105, -1.86, .014), (.12, .10, .025),
        mats['metal'], bevel=.009, parent=root)
    box('Parking prop clamp', (.07, -1.86, .37), (.10, .09, .065),
        silver, bevel=.009, parent=root)
    tube('Loose cosmetic coupling cable', [(-.045, -2.05, .39), (-.12, -2.03, .29),
         (-.15, -1.92, .27), (-.12, -1.78, .37)], .006, mats['dark'], root)


def _storage(mats, silver, root):
    box('Closed generic storage case', (0, -.985, .611), (.62, .38, .30),
        mats['dark'], bevel=.028, parent=root)
    box('Storage case lid rim', (0, -.985, .755), (.63, .39, .035),
        mats['carbon'], bevel=.014, parent=root)
    for x in (-.22, .22):
        box('Storage case clasp', (x, -1.18, .65), (.045, .021, .086),
            silver, bevel=.006, parent=root)
    for x in (-.20, 0, .20):
        box('Case lid shallow rib', (x, -.985, .777), (.025, .30, .014),
            mats['carbon'], bevel=.005, parent=root)
    tube('Case front handle', [(-.065, -1.19, .66), (-.065, -1.21, .61),
         (.065, -1.21, .61), (.065, -1.19, .66)], .008, mats['dark'], root)


def build_dronehunter_trailer(mats, root):
    """Return only the two trailer-wheel motion nodes, both local X."""
    silver = material('DroneHunter representative trailer galvanised metal',
                      (.46, .49, .50), roughness=.49, metallic=.62)
    _trailer_chassis(mats, silver, root)
    _storage(mats, silver, root)
    wheels = {}
    for side, name in ((-1, 'wheel_left'), (1, 'wheel_right')):
        wheels[name] = trailer_wheel(name, (side * .838, .16, .265), side,
                                     mats, silver, root)
    spare = trailer_wheel('Static front spare wheel', (0, -1.36, .623), -1,
                          mats, silver, root, moving=False)
    spare.rotation_euler.z = math.pi / 2
    box('Spare wheel exterior support', (0, -1.29, .605), (.10, .12, .14),
        silver, bevel=.006, parent=root)
    aircraft = bpy.data.objects.new('F700 parked exterior', None)
    bpy.context.collection.objects.link(aircraft)
    aircraft.parent = root
    aircraft.location = (0, .15, .468)
    parked_f700(mats, aircraft)
    root['carrier_note'] = 'Representative utility trailer; Fortem carrier pairing unverified.'
    root['artwork_note'] = 'Closed cosmetic exterior; six parked static rotors.'
    return wheels

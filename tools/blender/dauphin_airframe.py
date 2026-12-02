"""Blue/white AS365N3 exterior, guided by Eurocopter three-views and photographs."""

import math

from apache_primitives import box, cylinder, plate, sphere, tube
from crewed_surfaces import (aircraft_materials, fin, fuselage, gear, ring_x,
                             rotor, skin_patch, window)

BODY = [(-4.1,.025,.95,.04),(-3.95,.48,1.02,.30),(-3.65,.77,1.10,.47),
        (-3.2,.91,1.32,.72),(-2.65,1.0,1.40,.88),(-1.85,1.015,1.39,.94),
        (-.5,1.015,1.39,.94),(.8,.91,1.40,.88),(1.7,.70,1.48,.67),
        (2.5,.43,1.52,.42),(3.5,.29,1.57,.28),(4.7,.18,1.63,.17),
        (5.85,.14,1.66,.14)]


def build_dauphin(materials, root):
    m=aircraft_materials(materials)
    fuselage('Streamlined cabin and tapered tail boom',BODY,m['paint'],root)
    for side in (-1,1):
        # Photographed civilian-style stripe, no asserted unit or registration.
        lo,hi=(-.16,.005) if side==1 else (math.pi-.005,math.pi+.16)
        skin_patch('White waist stripe',BODY,[(-3.96,lo,hi),(1.55,lo,hi),(4.8,lo+.07,hi+.07)],m['white'],root)
        window('Pilot windscreen',BODY,-3.35,-2.64,.48,1.49,m,root,side)
        window('Pilot side',BODY,-2.55,-1.95,.18,.96,m,root,side)
        window('Front cabin',BODY,-1.83,-.66,.20,.90,m,root,side)
        window('Rear cabin',BODY,-.54,.65,.20,.86,m,root,side)
        # Door seam and handles are shallow surface furniture.
        x=side*1.023
        tube('Cabin sliding door lower rail',[(x,-.6,.92),(side*.94,.84,.95)],.016,m['metal'],root)
        box('Cabin door handle',(side*1.02,-.51,1.37),(.035,.17,.035),m['white'],.01,root)
        cylinder('Engine exhaust',(side*.61,1.1,2.54),(side*.68,1.48,2.49),.16,m['metal'],24,parent=root)
        cylinder('Exhaust dark throat',(side*.68,1.48,2.49),(side*.69,1.51,2.48),.125,m['dark'],24,parent=root)
        gear('Main gear', (side*.74,.54,.78),(side*.95,.54,.22),.22,m,root)
    # Two engines under the compact fairing immediately behind the rotor mast.
    fuselage('Engine fairing',[(-1.28,.20,2.3,.15),(-.88,.72,2.44,.42),
                              (.38,.72,2.45,.43),(1.2,.49,2.36,.31),(1.65,.12,2.10,.08)],m['paint'],root,32)
    for side in (-1,1):
        sphere('Intake black opening',(side*.48,-.88,2.57),(.19,.045,.19),m['dark'],root)
    cylinder('Rotor mast',(0,-.3,2.75),(0,-.3,3.45),.095,m['metal'],24,parent=root)
    main=rotor('main_rotor',(0,-.3,3.47),5.97,4,m,root,phase=.12,chord=.31)
    sphere('Rotor cap',(0,0,.03),(.26,.26,.12),m['paint'],main)
    # Ring is open through the tail, unlike a painted circle on a solid fin.
    ring_x('Fenestron duct',(0,6.63,1.54),.55,.84,.25,m['paint'],root)
    fin('Swept dorsal fin',[(5.98,2.02),(6.65,4.06),(7.42,4.06),(7.16,2.14)],.14,m['paint'],root)
    fin('Tail trailing fillet',[(7.12,1.0),(7.53,1.52),(7.15,2.15)],.13,m['paint'],root)
    tail=rotor('tail_rotor',(.02,6.63,1.54),.535,10,m,root,plane='x',chord=.095,
               angles=[math.radians(v) for v in [0,31,65,101,139,179,220,258,294,328]])
    plate('Tailplane',[(-1.625,4.62,1.68),(1.625,4.62,1.68),(1.625,5.17,1.68),(-1.625,5.17,1.68)],.06,m['paint'],root)
    for side in (-1,1):
        tip=fin('Tailplane endplate',[(4.47,1.20),(4.75,2.20),(5.17,2.20),(5.25,1.25)],.04,m['paint'],root)
        tip.location.x=side*1.60
        sphere('Navigation light',(side*1.63,4.87,1.85),(.035,.055,.03),m['marking_red'] if side<0 else m['lens'],root)
    gear('Nose gear',(0,-3.10,.66),(0,-3.10,.22),.22,m,root,double=True)
    tube('Belly aerial',[(0,2.35,1.12),(0,2.4,.87)],.012,m['dark'],root)
    return {'main_rotor':main,'tail_rotor':tail}

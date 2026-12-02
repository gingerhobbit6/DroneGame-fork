"""RAF green Chinook exterior. Conventional tanks, no refuelling probe."""

import math

from apache_primitives import box, cylinder, sphere, tube
from crewed_surfaces import (aircraft_materials, fuselage, gear, rotor,
                             roundel, skin_patch, window)

BODY=[(-7.80,.05,1.85,.07),(-7.55,.72,1.99,.69),(-7.05,1.08,2.10,1.05),
      (-6.3,1.32,2.15,1.33),(-5.3,1.40,2.18,1.45),(-3.4,1.40,2.18,1.45),
      (0,1.40,2.18,1.45),(3.8,1.4,2.18,1.45),(5.5,1.37,2.25,1.38),
      (6.8,1.05,2.62,.98),(7.8,.69,3.02,.58)]


def build_chinook(materials, root):
    m=aircraft_materials(materials)
    fuselage('Long cabin with upswept closed ramp',BODY,m['paint'],root)
    for side in (-1,1):
        window('Forward cockpit',BODY,-7.57,-6.42,.16,1.48,m,root,side)
        window('Pilot side',BODY,-6.31,-5.68,.12,.91,m,root,side)
        window('Pilot lower pane',BODY,-7.35,-6.46,-.47,.08,m,root,side)
        for y in (-4.6,-2.6,-.6,1.4,3.4):
            sphere('Circular cabin window rubber',(side*1.401,y,2.48),(.026,.26,.26),m['rubber'],root)
            sphere('Circular cabin window',(side*1.424,y,2.48),(.022,.224,.224),m['glass'],root)
        pod=fuselage('Long side fuel sponson',[(-5.65,.06,1.28,.08),(-5.15,.40,1.24,.42),
                     (-3.8,.45,1.24,.45),(3.4,.45,1.24,.45),(4.65,.36,1.30,.36),(5.25,.08,1.43,.12)],m['paint'],root,32)
        pod.location.x=side*1.27
        # The two external engine barrels sit beside the aft pylon.
        cylinder('Engine cowling',(side*1.54,4.65,3.61),(side*1.54,6.75,3.61),.47,m['panel'],32,parent=root)
        cylinder('Forward engine intake',(side*1.54,4.61,3.61),(side*1.54,4.64,3.61),.39,m['dark'],32,parent=root)
        cylinder('Engine exhaust lip',(side*1.54,6.68,3.61),(side*1.54,7.01,3.61),.40,m['metal'],32,parent=root)
        cylinder('Exhaust opening',(side*1.54,7.015,3.61),(side*1.54,7.03,3.61),.345,m['dark'],32,parent=root)
        gear('Forward main gear',(side*1.25,-4.5,1.15),(side*1.62,-4.5,.35),.35,m,root,double=True)
        gear('Aft gear',(side*1.0,4.65,1.15),(side*1.25,4.65,.35),.35,m,root)
        roundel((side*1.42,4.25,2.45),.24,m,root,side)
        # Closed crew-door outline and hinges, individual maintenance details approximate.
        x=side*1.425
        tube('Crew doorway',[(x,-5.52,1.28),(x,-5.52,3.1),(x,-4.89,3.1),(x,-4.89,1.28)],.012,m['seam'],root)
        for z in (1.75,2.8):box('Door hinge',(x,-4.87,z),(.04,.09,.11),m['panel'],.01,root)
    fuselage('Forward transmission pylon',[(-6.80,.40,3.4,.20),(-6.4,.75,3.65,.57),
              (-5.8,.73,3.65,.68),(-4.9,.50,3.5,.42),(-3.9,.12,3.46,.12)],m['paint'],root,32)
    fuselage('Tall aft transmission pylon',[(3.65,.20,3.5,.20),(4.75,.70,4.10,.95),
              (5.90,.82,4.19,1.03),(6.75,.70,4.02,.88),(7.5,.40,3.72,.50)],m['paint'],root,32)
    for y,z in [(-5.92,4.60),(5.93,5.71)]:
        cylinder('Rotor mast',(0,y,z-.45),(0,y,z),.13,m['metal'],24,parent=root)
    front=rotor('rotor_front',(0,-5.92,4.60),9.145,3,m,root,phase=math.pi/6,chord=.65)
    rear=rotor('rotor_rear',(0,5.93,5.71),9.145,3,m,root,phase=-math.pi/6,chord=.65)
    for pivot in (front,rear):sphere('Rotor head',(0,0,0),(.42,.42,.14),m['metal'],pivot)
    sphere('Nose optical turret',(0,-7.5,1.39),(.23,.25,.23),m['panel'],root)
    sphere('Turret glazing',(0,-7.73,1.39),(.13,.025,.11),m['lens'],root)
    for x in (-.5,.5):tube('Nose aerial',[(x,-7.25,1.2),(x,-7.57,.95)],.018,m['dark'],root)
    return {'rotor_front':front,'rotor_rear':rear}

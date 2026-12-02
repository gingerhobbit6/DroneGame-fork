"""RAF A400M Atlas flight exterior, gear and ramp closed, four eight-blade props."""

import math

from apache_primitives import box, cylinder, sphere, tube
from crewed_surfaces import (aircraft_materials, fin, fuselage, rotor, roundel,
                             skin_patch, window, wing)

BODY=[(-22.5455,.04,5.35,.06),(-22.0,.85,5.45,.80),(-20.8,1.55,5.65,1.48),
      (-18.5,2.35,5.85,2.45),(-15.5,2.8,5.8,2.8),(-10,2.8,5.8,2.8),
      (0,2.8,5.8,2.8),(8,2.8,5.8,2.8),(12.5,2.45,6.15,2.45),
      (16.5,1.55,6.92,1.55),(20.5,.55,7.38,.55),(22.5455,.02,7.55,.03)]


def build_a400m(materials,root):
    m=aircraft_materials(materials)
    fuselage('Atlas fuselage and raised tail cone',BODY,m['paint'],root,64)
    for side in (-1,1):
        window('Cockpit front',BODY,-21.05,-19.95,.61,1.46,m,root,side)
        window('Cockpit side',BODY,-19.84,-18.55,.42,1.02,m,root,side)
        wing('High main wing',[(1.8,-8.1,1.7,8.1,.75),(8,-5.1,2.7,8.05,.68),
             (15,-1.9,3.4,7.90,.46),(21.1785,1.0,3.9,7.6,.20)],m['paint'],root,side)
        # Main gear bays bulge below the mid-fuselage, doors remain closed in flight.
        pod=fuselage('Landing gear sponson',[(-5.8,.12,3.4,.12),(-4.5,.64,3.35,.58),
                   (5.8,.64,3.35,.58),(7.7,.18,3.63,.18)],m['panel'],root,32)
        pod.location.x=side*2.05
        roundel((side*2.81,5.9,6.15),.40,m,root,side)
        for y in (-14.7,7.4):
            tube('Door outline',[(side*2.73,y,5.7),(side*2.59,y,7.0),
                 (side*2.59,y+1,7.0),(side*2.73,y+1,5.7),(side*2.73,y,5.7)],.018,m['panel'],root)
        # Thin fairings and flap breaks make the planform readable without fake armament.
        for x,y in [(7,3.2),(12,3.5),(17,3.8)]:
            sphere('Flap track fairing',(side*x,y,7.65),(.16,.9,.19),m['panel'],root)
    moving={}
    for side in (-1,1):
        for index,(x,y) in enumerate([(6.6,-9.0),(13.7,-5.7)]):
            nac=fuselage('Turboprop nacelle',[(y,.20,7.1,.25),(y+.42,.73,7.1,.76),
                         (y+2.8,.72,7.1,.72),(y+4.8,.38,7.25,.42)],m['panel'],root,40)
            nac.location.x=side*x
            sphere('Lower intake',(side*x,y+.65,6.48),(.45,.35,.21),m['dark'],root)
            cylinder('Propeller shaft',(side*x,y-.28,7.1),(side*x,y+.1,7.1),.18,m['metal'],24,parent=root)
            name=f"propeller_{'l' if side<0 else 'r'}{index+1}"
            pivot=rotor(name,(side*x,y-.3,7.1),2.665,8,m,root,plane='y',phase=index*.18,chord=.40,berp=True)
            sphere('Spinner',(0,-.12,0),(.40,.59,.40),m['paint'],pivot)
            moving[name]=pivot
    fin('High swept vertical tail',[(10.7,7.65),(18.6,14.7),(21.9,14.7),(21.9,7.55)],.40,m['paint'],root)
    for side in (-1,1):
        wing('High T-tail',[(.12,17.9,22.0,14.25,.25),(8.9,21.3,23.8,14.4,.13)],m['paint'],root,side)
    # Main body length follows the EASA fuselage envelope; tailplane must remain inside it.
    for obj in list(root.children):
        if obj.name.startswith('High T-tail'):
            for v in obj.data.vertices:v.co.y-=1.3
    tube('Upper communications aerial',[(0,-5.6,8.62),(0,-5.7,9.05)],.035,m['panel'],root)
    return moving

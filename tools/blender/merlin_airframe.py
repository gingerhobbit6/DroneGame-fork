"""Royal Navy Merlin Mk2 with unfolded rotors and closed doors, no Crowsnest bag."""

import math

from apache_primitives import box, cylinder, sphere, tube
from crewed_surfaces import (aircraft_materials, fin, fuselage, gear, rotor,
                             roundel, skin_patch, window, wing)

BODY=[(-6.50,.05,1.70,.08),(-6.25,.62,1.75,.62),(-5.7,1.03,1.95,1.06),
      (-4.8,1.24,2.15,1.37),(-3.6,1.32,2.20,1.42),(-1,1.32,2.20,1.42),
      (1.6,1.30,2.25,1.39),(3.3,1.12,2.4,1.2),(4.5,.84,2.75,.85),
      (6.6,.52,3.13,.52),(9.4,.28,3.57,.28),(11.7,.14,3.9,.15)]


def build_merlin(materials, root):
    m=aircraft_materials(materials)
    fuselage('Large cabin and rising tail boom',BODY,m['paint'],root)
    for side in (-1,1):
        window('Front windscreen',BODY,-6.27,-4.98,.23,1.48,m,root,side)
        window('Pilot side',BODY,-4.85,-4.12,.10,.99,m,root,side)
        window('Pilot lower pane',BODY,-6.05,-5.08,-.48,.15,m,root,side)
        for y in (-2.1,-.15,1.8):window('Cabin window',BODY,y,y+.54,.08,.42,m,root,side)
        pod=fuselage('Main gear fairing',[(.4,.08,1.1,.10),(.9,.42,1.12,.43),
                      (2.4,.43,1.13,.43),(3.1,.15,1.28,.18)],m['paint'],root,32)
        pod.location.x=side*1.13
        gear('Main gear',(side*1.22,1.80,1.2),(side*1.42,1.80,.34),.34,m,root,double=True)
        roundel((side*1.14,3.1,2.8),.19,m,root,side)
        x=side*1.33
        tube('Crew door seam',[(x,-3.9,1.04),(x,-3.9,3.26),(x,-2.85,3.26),(x,-2.85,1.04)],.014,m['seam'],root)
        box('Door handle',(x,-3.02,2.05),(.035,.16,.04),m['metal'],.01,root)
        for y in (-2.8,-.2,1.9):
            cylinder('Cabin access point',(side*1.33,y,1.3),(side*1.35,y,1.3),.065,m['panel'],16,parent=root)
    # Three upper engine fairings distinguish Merlin from a twin-engine cabin.
    for x,start in [(-.84,-1.95),(.84,-1.95),(0,-.35)]:
        housing=fuselage('Engine nacelle',[(start,.13,3.68,.13),(start+.3,.38,3.9,.39),
                   (start+1.9,.38,3.9,.39),(start+2.55,.21,3.76,.22)],m['panel'],root,32)
        housing.location.x=x
        sphere('Engine inlet',(x,start+.12,3.90),(.27,.07,.27),m['dark'],root)
        cylinder('Exhaust',(x,start+2.26,3.8),(x,start+2.66,3.78),.21,m['metal'],24,parent=root)
        cylinder('Exhaust dark core',(x,start+2.67,3.78),(x,start+2.69,3.78),.17,m['dark'],24,parent=root)
    sphere('Transmission fairing',(0,-1.2,3.7),(.70,.88,.70),m['paint'],root)
    cylinder('Main mast',(0,-1.2,4.12),(0,-1.2,4.76),.14,m['metal'],24,parent=root)
    main=rotor('main_rotor',(0,-1.2,4.80),9.295,5,m,root,phase=.2,chord=.55,berp=True)
    sphere('Rotor head',(0,0,0),(.48,.48,.15),m['metal'],main)
    fin('Tail fin',[(9.7,3.56),(11.45,6.48),(12.72,6.5),(12.65,3.8),(11.7,3.62)],.22,m['paint'],root)
    tail=rotor('tail_rotor',(-.32,11.95,5.20),1.48,4,m,root,plane='x',phase=.17,chord=.23)
    for side in (-1,1):
        wing('Tail stabiliser',[(.1,9.3,10.3,3.85,.12),(2.3,10.00,10.7,3.85,.065)],m['paint'],root,side)
    # Mk2's shallow ventral radar fairing, rather than the transport Mk4 ramp shape.
    sphere('Ventral radar radome',(0,-3.75,.70),(.82,1.00,.40),m['panel'],root)
    gear('Nose gear',(0,-5.30,1.2),(0,-5.30,.30),.30,m,root,double=True)
    for side in (-1,1):sphere('Nose sensor housing',(side*.71,-5.93,1.85),(.12,.10,.12),m['panel'],root)
    tube('Tail underside aerial',[(0,5.4,2.56),(0,5.5,2.18)],.023,m['dark'],root)
    return {'main_rotor':main,'tail_rotor':tail}

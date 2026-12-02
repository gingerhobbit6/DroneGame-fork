"""747-8 Intercontinental passenger exterior, generic livery and gear up."""

import math

from apache_primitives import box, sphere, tube
from airliner_parts import cabin_window, nacelle
from crewed_surfaces import (aircraft_materials, fin, fuselage, skin_patch,
                             window, wing)

BODY=[(-38.15,.025,7.8,.05),(-37.4,.9,7.8,.85),(-36.0,1.9,8.05,1.9),
      (-34.2,2.65,8.20,3.05),(-31.5,3.10,8.30,4.00),(-28.0,3.25,8.30,4.10),
      (-22.0,3.25,8.30,4.10),(-17.5,3.25,8.10,3.90),(-12.5,3.25,7.20,3.00),
      (0,3.25,7.20,3.00),(18,3.25,7.20,3.00),(24,3.04,7.22,2.78),
      (29,2.40,7.38,2.24),(33,1.48,7.67,1.43),(36,.66,8.0,.65),(38.15,.025,8.25,.04)]


def build_boeing747(materials,root):
    m=aircraft_materials(materials)
    fuselage('Long passenger fuselage with extended upper deck',BODY,m['paint'],root,64)
    for side in (-1,1):
        window('Cockpit forward',BODY,-35.55,-34.85,.81,1.45,m,root,side)
        window('Cockpit side',BODY,-34.70,-33.75,.65,1.06,m,root,side)
        for i in range(98):
            y=-32+i*.60
            if any(abs(y-door)<.65 for door in (-30,-17,-3,11,25)):continue
            cabin_window('Main-deck passenger window',BODY,y,8.06,.25,.36,m,root,side)
        for i in range(24):
            cabin_window('Upper-deck passenger window',BODY,-30+i*.59,10.75,.24,.32,m,root,side)
        # Narrow blue waist stripe is intentionally airline-neutral.
        lo,hi=(-.16,-.11) if side>0 else (math.pi+.11,math.pi+.16)
        skin_patch('Generic blue cheatline',BODY,[(-35,lo,hi),(27.5,lo,hi)],m['roundel_blue'],root,.027)
        wing('Swept main wing with raked tip',[(2.1,-9.0,11.9,5.70,1.1),
             (12,-2.4,11.3,6.05,.83),(23,5.6,13.8,7.1,.46),
             (31.1,12.1,16.1,8.3,.20),(34.2,15.2,16.8,8.7,.075)],m['panel'],root,side)
        wing('Swept horizontal stabiliser',[(.7,24.3,34.0,9.0,.52),
             (11.1,32.3,36.25,10.0,.16)],m['panel'],root,side)
        for x,y,z in [(10,-7.2,4.7),(20,1.2,5.9)]:
            nacelle('GEnx-style exterior',side*x,y,z,5.3,1.48,m,root)
            box('Engine pylon',(side*x,y+2.75,z+1.43),(.45,3.7,1.4),m['panel'],.15,root)
        for x,y,z in [(8,11.5,5.4),(14,12.3,5.7),(21,13.7,6.6)]:
            sphere('Flap track fairing',(side*x,y,z),(.28,1.7,.30),m['panel'],root)
        tube('Flap division',[(side*6.1,9.3,6.00),(side*17,10.7,6.66),(side*26,13.4,7.67)],.028,m['seam'],root)
    fin('Swept blue vertical fin',[(22.9,9.3),(32.3,19.4),(36.2,19.4),(35.7,8.8)],.65,m['roundel_blue'],root)
    # Closed lower fuselage and gear-door outlines, no exposed landing wheels in flight.
    sphere('Wing-body fairing',(0,2.0,4.56),(4.0,11.8,.85),m['panel'],root)
    tube('Nose gear door seam',[(-.43,-30,4.45),(-.43,-27,4.26),(.43,-27,4.26),(.43,-30,4.45)],.018,m['panel'],root)
    return {}

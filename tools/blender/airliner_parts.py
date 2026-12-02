"""Cosmetic jet nacelles and small fuselage details for original aircraft art."""

import math

from apache_primitives import cylinder, sphere, tube
from crewed_surfaces import fuselage, ring_x, section_at, skin_patch


def nacelle(name, x, y, z, length, radius, mats, root, fan=True):
    housing=fuselage(name+' cowling',[(0,radius*.94,0,radius*.94),
        (length*.12,radius,0,radius),(length*.55,radius*.91,0,radius*.91),
        (length*.85,radius*.71,0,radius*.71),(length,radius*.58,0,radius*.58)],mats['paint'],root,48)
    housing.location=(x,y,z)
    lip=ring_x(name+' intake lip',(0,0,0),radius*.82,radius,.14,mats['metal'],root)
    lip.rotation_euler.z=math.pi/2;lip.location=(x,y-.06,z)
    cylinder(name+' inlet shadow',(x,y-.08,z),(x,y-.09,z),radius*.82,mats['dark'],48,parent=root)
    if fan:
        # Static exterior fan impression only, no mechanically modelled engine.
        for i in range(24):
            a=i*math.tau/24
            tube(name+' visible fan mark',[(x+radius*.22*math.cos(a),y-.10,z+radius*.22*math.sin(a)),
                 (x+radius*.72*math.cos(a+.16),y-.10,z+radius*.72*math.sin(a+.16))],radius*.015,mats['metal'],root)
        sphere(name+' spinner',(x,y-.12,z),(radius*.23,radius*.19,radius*.23),mats['metal'],root)
    cylinder(name+' exhaust',(x,y+length-.05,z),(x,y+length+.08,z),radius*.48,mats['metal'],32,parent=root)
    cylinder(name+' dark exhaust',(x,y+length+.085,z),(x,y+length+.09,z),radius*.38,mats['dark'],32,parent=root)


def cabin_window(name, sections, y, z, width, height, mats, root, side):
    _,centre,half=section_at(sections,y)
    angle=math.asin(max(-.95,min(.95,(z-centre)/half)))
    delta=height/(2*half*max(.25,math.cos(angle)))
    lo,hi=angle-delta,angle+delta
    if side<0:lo,hi=math.pi-hi,math.pi-lo
    skin_patch(name,sections,[(y-width/2,lo,hi),(y+width/2,lo,hi)],mats['glass'],root,.022,4)

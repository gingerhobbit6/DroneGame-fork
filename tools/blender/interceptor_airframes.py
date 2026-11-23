"""Original exterior interpretations of four interceptor drones."""
import math

from apache_primitives import box, cylinder, sphere, tube
from crewed_surfaces import aircraft_materials, fin, fuselage, rotor, skin_patch, wing
from projectile_shapes import band, fins, shell


def axial_quad(m, root, radius, arm_y, prop_radius, body_radius, name):
    pivots={}
    for i in range(4):
        a=math.pi/4+i*math.pi/2
        x,z=radius*math.cos(a),radius*math.sin(a)
        cylinder('Motor support',(body_radius*math.cos(a),arm_y,body_radius*math.sin(a)),
                 (x,arm_y,z),.013,m['carbon'],20,parent=root)
        cylinder('Motor housing',(x,arm_y-.10,z),(x,arm_y+.02,z),.025,m['panel'],24,parent=root)
        sphere('Motor forward cap',(x,arm_y-.10,z),(.025,.035,.025),m['panel'],root)
        key=f'rotor_{i+1}'
        pivots[key]=rotor(key,(x,arm_y+.025,z),prop_radius,2,m,root,plane='y',phase=i*.4,chord=.027)
    return pivots


def build_sting(materials, root):
    m=aircraft_materials(materials)
    shell('STING cylindrical body',[(-.30,.005),(-.27,.045),(-.23,.070),(.22,.070),(.30,.043)],m['paint'],root)
    band('Pale nose sleeve',-.16,.13,.071,m['foam'],root)
    sphere('Forward camera',(0,-.285,.030),(.014,.008,.012),m['lens'],root)
    fins('Two short body stabilisers',[(-.08,.067),(-.06,.22),(.035,.22),(.05,.067)],m['carbon'],root,count=2,phase=0)
    pivots=axial_quad(m,root,.29,.16,.127,.068,'STING')
    for x in (-.03,.03):box('Rear foot',(x,.305,-.015),(.012,.025,.07),m['panel'],.003,root)
    tube('Rear antenna',[(0,.27,.06),(0,.36,.07)],.002,m['dark'],root)
    return pivots


def build_p1sun(materials, root):
    m=aircraft_materials(materials)
    shell('P1-SUN body',[(-.375,.004),(-.36,.035),(-.30,.065),(-.22,.072),(.27,.072),(.375,.047)],m['paint'],root)
    sphere('Nose camera visor',(0,-.329,.049),(.047,.04,.013),m['glass'],root)
    fins('Wide motor struts',[(.015,.07),(.07,.30),(.16,.30),(.20,.07)],m['carbon'],root)
    pivots=axial_quad(m,root,.30,.11,.13,.07,'P1-SUN')
    fins('Aft stabiliser vanes',[(.24,.069),(.31,.14),(.36,.14),(.37,.048)],m['panel'],root)
    for y in (-.22,.27):band('Body seam',y,.002,.0725,m['seam'],root)
    tube('Small rear aerial',[(.05,.32,.04),(.06,.405,.07)],.0016,m['dark'],root)
    return pivots


def build_dronehunter(materials, root):
    m=aircraft_materials(materials)
    box('Lower equipment frame',(0,0,.40),(.43,.53,.17),m['carbon'],.04,root)
    box('Cream upper body',(0,0,.535),(.51,.57,.12),m['paint'],.06,root)
    sphere('Top battery hump',(0,.03,.595),(.15,.25,.06),m['panel'],root)
    pivots={}
    centres=[(-.37,-.515),(.37,-.515),(-.69,0),(.69,0),(-.37,.515),(.37,.515)]
    for i,(x,y) in enumerate(centres):
        cylinder('Carbon arm',(x*.22,y*.3,.46),(x,y,.53),.021,m['carbon'],24,parent=root)
        cylinder('Motor',(x,y,.52),(x,y,.61),.044,m['dark'],24,parent=root)
        key=f'rotor_{i+1}'
        pivots[key]=rotor(key,(x,y,.62),.30,2,m,root,phase=i*.27,chord=.035)
    for x in (-.22,.22):
        tube('Landing leg',[(x*.8,.12,.39),(x,.16,.04),(x,-.19,.025)],.013,m['carbon'],root)
        tube('Skid foot',[(x,-.29,.014),(x,.28,.014)],.014,m['rubber'],root)
        box('Net cartridge',(x,-.24,.30),(.16,.25,.22),m['dark'],.016,root)
        box('Pale net cartridge face',(x,-.371,.30),(.13,.01,.17),m['foam'],.014,root)
    box('Central radar face',(0,-.30,.41),(.15,.025,.13),m['panel'],.015,root)
    sphere('Forward optical camera',(0,-.32,.40),(.022,.013,.022),m['lens'],root)
    tube('Rear aerial',[(.16,.20,.55),(.16,.20,.69)],.003,m['dark'],root)
    return pivots


def build_merops(materials, root):
    m=aircraft_materials(materials)
    sections=[(-.475,.015,0,.012),(-.45,.10,.015,.07),
             (-.34,.145,.03,.10),(-.13,.145,.035,.11),(.18,.105,.04,.085),
             (.34,.06,.04,.05),(.43,.025,.04,.028)]
    fuselage('Rounded Surveyor body',sections,m['paint'],root)
    for side in (-1,1):
        wing('Straight main wing',[(.10,-.08,.10,.08,.026),(.61,-.05,.10,.075,.014)],m['paint'],root,side)
        obj=fin('Wingtip vertical plate',[(-.09,-.07),(-.09,.22),(.08,.21),(.13,-.07)],.015,m['panel'],root)
        obj.location.x=side*.61
        # Four canted tail surfaces in the public US Army photograph.
        for sign in (-1,1):
            surf=wing('Tail surface',[(.02,.22,.36,.04,.009),(.22,.30,.40,.04,.005)],m['paint'],root,side)
            surf.rotation_euler.y=sign*math.pi/4
    sphere('Camera surround',(0,-.471,-.005),(.036,.010,.023),m['dark'],root)
    sphere('Nose camera glass',(0,-.482,-.005),(.019,.003,.016),m['lens'],root)
    skin_patch('Hatch outline',sections,[(-.248,.97,2.17),(.008,.97,2.17)],m['seam'],root,.001)
    skin_patch('Conforming top access hatch',sections,[(-.244,1.0,2.14),(.004,1.0,2.14)],m['panel'],root,.0017)
    for x in (-.065,.065):box('Hatch hinge',(x,-.005,.128),(.022,.025,.009),m['metal'],.002,root)
    prop=rotor('propeller',(0,.45,.04),.165,2,m,root,plane='y',phase=.35,chord=.026)
    return {'propeller':prop}

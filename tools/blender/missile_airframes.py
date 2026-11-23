"""Six researched exterior visual studies. No internals, staging or ballistics."""
import math

from apache_primitives import box, cylinder, sphere
from crewed_surfaces import aircraft_materials
from projectile_shapes import aft_face, band, fins, join_lines, shell


def build_camm(materials, root):
    m=aircraft_materials(materials)
    shell('CAMM body',[(-1.13,.083),(1.58,.083),(1.6,.073)],m['paint'],root)
    shell('White ogive radome',[(-1.6,.001),(-1.52,.027),(-1.38,.055),(-1.22,.076),(-1.13,.083)],m['white'],root)
    fins('Four deployed tail fins',[(1.03,.079),(1.20,.23),(1.48,.23),(1.51,.079)],m['carbon'],root)
    join_lines([-.88,-.18,.72,1.49],.083,m,root)
    band('Muted identification band',-.75,.027,.084,m['warning'],root)
    band('Aft brown identification band',.62,.025,.084,m['seam'],root)
    for angle in (0,math.pi):
        sphere('Small external fairing',(.084*math.cos(angle),-.6,.084*math.sin(angle)),(.008,.20,.008),m['panel'],root)
    aft_face(1.6,.076,m,root)
    return {}


def build_amraam(materials, root):
    m=aircraft_materials(materials)
    shell('AIM-120C grey body',[(-1.28,.0889),(1.81,.0889),(1.83,.078)],m['paint'],root)
    shell('White nose radome',[(-1.83,.001),(-1.71,.034),(-1.53,.066),(-1.36,.084),(-1.28,.0889)],m['white'],root)
    fins('Clipped C mid-body wings',[(-.10,.087),(.22,.21335),(.51,.21335),(.58,.087)],m['panel'],root)
    fins('Clipped tail controls',[(1.38,.086),(1.51,.21335),(1.77,.21335),(1.79,.086)],m['panel'],root)
    join_lines([-1.27,-.71,.62,1.25],.0889,m,root)
    for y,mat in [(-.61,m['warning']),(1.17,m['seam'])]:band('Narrow body band',y,.033,.0898,mat,root)
    box('External cable fairing',(0,.25,-.09),(.039,1.34,.019),m['panel'],.006,root)
    aft_face(1.83,.079,m,root)
    return {}


def build_starstreak(materials, root):
    m=aircraft_materials(materials)
    # Public Thales product image shows the three darts ahead of the carrier.
    # These are closed solids; the open exhibit's internal fittings are omitted.
    shell('Closed carrier exterior',[(-.20,.0635),(.57,.0635),(.69,.070),(.70,.065)],m['paint'],root)
    band('Forward carrier collar',-.18,.018,.069,m['metal'],root)
    fins('Four carrier tail fins',[(.43,.061),(.48,.126),(.58,.126),(.59,.061)],m['panel'],root,phase=0)
    for i in range(3):
        a=math.tau*i/3+math.pi/2
        x,z=.043*math.cos(a),.043*math.sin(a)
        shell('Visible dart exterior',[(-.70,.001),(-.66,.009),(-.61,.012),(-.16,.012)],m['metal'],root,x,z)
        fins('Dart small exterior fins',[(-.53,.011),(-.51,.029),(-.49,.029),(-.49,.011)],m['panel'],root,
             thickness=.0013,x=x,z=z,phase=a)
    join_lines([-.08,.35],.0635,m,root)
    aft_face(.70,.066,m,root)
    return {}


def build_lmm(materials, root):
    m=aircraft_materials(materials)
    shell('LMM shell',[(-.47,.038),(.63,.038),(.65,.032)],m['paint'],root)
    shell('Pointed silver nose',[(-.65,.0008),(-.61,.013),(-.55,.028),(-.47,.038)],m['metal'],root)
    fins('Four forward controls',[(-.46,.036),(-.34,.13),(-.28,.13),(-.30,.036)],m['panel'],root)
    fins('Four aft fins',[(.48,.036),(.57,.102),(.62,.102),(.63,.036)],m['panel'],root)
    join_lines([-.28,.14,.49],.038,m,root)
    for i in range(4):
        a=math.tau*i/4
        # The photographed pale apertures sit flush on the tapered nose.
        for y,radius in [(-.49,.0358),(-.518,.0323)]:
            window=sphere('Flush nose aperture',(radius*math.cos(a),y,radius*math.sin(a)),
                          (.0013,.011,.006),m['white'],root,16,8)
            window.rotation_euler.y=-a
    aft_face(.65,.033,m,root)
    return {}


def build_coyote2(materials, root):
    m=aircraft_materials(materials)
    shell('Black composite Coyote Block 2',[(-.50,.078),(-.40,.080),(.48,.075),(.60,.062)],m['paint'],root)
    shell('Blunt pale radome',[(-.60,.006),(-.585,.040),(-.55,.068),(-.50,.078)],m['white'],root)
    fins('Short forward fins',[(-.28,.076),(-.18,.16),(-.01,.16),(.04,.077)],m['panel'],root)
    fins('Long swept rear fins',[(.21,.073),(.47,.29),(.58,.29),(.57,.065)],m['carbon'],root)
    band('Yellow exterior band',-.37,.025,.081,m['warning'],root)
    join_lines([-.44,-.08,.38],.080,m,root)
    # Cosmetic intake blister and a dark aft face, with no turbine internals.
    sphere('Ventral intake fairing',(0,.14,-.077),(.049,.18,.027),m['panel'],root)
    sphere('Intake opening',(0,-.015,-.09),(.032,.008,.018),m['dark'],root)
    aft_face(.60,.063,m,root)
    return {}


def build_frankenburg(materials, root):
    m=aircraft_materials(materials)
    shell('Mark I closed body',[(-.325,.012),(-.31,.026),(-.27,.033),(.28,.033),(.325,.028)],m['paint'],root)
    sphere('Dark nose aperture',(0,-.325,0),(.013,.003,.013),m['lens'],root)
    fins('Four broad mid-body fins',[(-.01,.032),(.13,.09),(.14,.09),(.14,.032)],m['panel'],root)
    fins('Four tail fins',[(.255,.031),(.27,.09),(.315,.09),(.32,.029)],m['panel'],root)
    join_lines([-.08,.22],.033,m,root)
    aft_face(.325,.028,m,root)
    return {}

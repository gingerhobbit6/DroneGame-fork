"""RAF Typhoon FGR4 clean flight silhouette, no external stores."""

from apache_primitives import box, cylinder, sphere, tube
from crewed_surfaces import aircraft_materials, fin, fuselage, roundel, skin_patch, wing

BODY=[(-7.98,.015,1.66,.015),(-7.3,.29,1.63,.27),(-6.2,.51,1.62,.44),
      (-5.1,.64,1.64,.53),(-3.8,.80,1.66,.59),(-2.2,.89,1.63,.68),
      (-.5,1.02,1.57,.72),(1.8,1.15,1.53,.74),(4.9,1.05,1.55,.66),
      (6.9,.84,1.56,.55),(7.98,.78,1.56,.50)]


def build_typhoon(materials,root):
    m=aircraft_materials(materials)
    fuselage('Slender nose and twin-engine fuselage',BODY,m['paint'],root,48)
    # Cockpit canopy has a separate raised outline, fairing and framing bow.
    canopy=[(-5.65,.10,2.04,.08),(-5.1,.42,2.13,.42),(-4.48,.52,2.15,.61),
            (-3.5,.49,2.18,.59),(-2.6,.31,2.14,.35),(-2.15,.035,2.07,.025)]
    fuselage('Bubble canopy',canopy,m['glass'],root,40)
    for side in (-1,1):
        tube('Canopy sill',[(side*.10,-5.65,2.07),(side*.49,-4.5,2.08),
                           (side*.49,-3.5,2.1),(side*.04,-2.15,2.09)],.025,m['panel'],root)
        wing('Delta main wing',[(.65,-2.15,5.65,1.45,.25),
             (5.475,3.75,5.18,1.55,.065)],m['paint'],root,side)
        wing('Forward canard',[(.62,-4.7,-2.9,1.95,.10),(2.8,-3.28,-2.72,2.02,.045)],m['paint'],root,side)
        # Twin chin intake ducts: dark mouths sit ahead of the solid cosmetic ducts.
        box('Intake duct',(side*.46,-1.15,.98),(.82,2.9,.80),m['panel'],.08,root)
        box('Dark intake mouth',(side*.46,-2.62,.98),(.70,.018,.62),m['dark'],.045,root)
        cylinder('Exhaust nozzle',(side*.46,7.26,1.55),(side*.46,7.98,1.55),.46,m['metal'],32,parent=root)
        cylinder('Exhaust darkness',(side*.46,7.986,1.55),(side*.46,7.99,1.55),.382,m['dark'],32,parent=root)
        # Defensive-aids wingtip pods are airframe fittings, not missiles.
        pod=fuselage('Wingtip pod',[(3.12,.025,1.57,.025),(3.42,.115,1.57,.115),
                      (5.40,.115,1.57,.115),(5.78,.03,1.57,.03)],m['panel'],root,24)
        pod.location.x=side*5.36
        roundel((side*1.05,.0,1.72),.15,m,root,side)
        tube('Elevon seam',[(side*1.3,4.7,1.55),(side*5.10,4.94,1.59)],.009,m['seam'],root)
    fin('Swept single vertical fin',[(3.05,2.04),(5.87,5.05),(7.28,5.05),(7.48,2.04)],.15,m['paint'],root)
    sphere('PIRATE fairing',(-.49,-5.40,2.12),(.15,.32,.15),m['panel'],root)
    sphere('Optical window',(-.49,-5.68,2.13),(.09,.035,.09),m['lens'],root)
    tube('Canopy bow',[(-.40,-5.03,2.19),(-.25,-4.98,2.52),(0,-4.98,2.60),
                       (.25,-4.98,2.52),(.40,-5.03,2.19)],.024,m['panel'],root)
    return {}

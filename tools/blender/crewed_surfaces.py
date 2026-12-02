"""Original cosmetic aircraft surfaces. Metres, Z up, nose towards -Y."""

import math

import bpy
from mathutils import Vector

from apache_primitives import box, cylinder, mesh, plate, sphere, tube


def empty(name, position, root):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent, obj.location = root, position
    return obj


def section_at(sections, y):
    """Linear axial stations avoid overshoot of published overall envelopes."""
    for a, b in zip(sections, sections[1:]):
        if y <= b[0]:
            t = max(0, min(1, (y - a[0]) / (b[0] - a[0])))
            return tuple(a[i] * (1 - t) + b[i] * t for i in range(1, 4))
    return sections[-1][1:]


def skin_point(sections, y, angle, offset=0):
    width, centre, height = section_at(sections, y)
    return ((width + offset) * math.cos(angle), y, centre + (height + offset) * math.sin(angle))


def fuselage(name, sections, mat, root, rings=48):
    verts = [skin_point(sections, y, i * math.tau / rings)
             for y, *_ in sections for i in range(rings)]
    faces = [tuple(reversed(range(rings)))]
    for j in range(len(sections) - 1):
        for i in range(rings):
            k = (i + 1) % rings
            faces.append((j * rings + i, j * rings + k, (j + 1) * rings + k, (j + 1) * rings + i))
    faces.append(tuple((len(sections) - 1) * rings + i for i in range(rings)))
    return mesh(name, verts, faces, mat, smooth=True, parent=root)


def skin_patch(name, sections, stations, mat, root, offset=.014, columns=12):
    """Conforming colour/glass patches, with (y, lower-angle, upper-angle) rows."""
    # Insert shell stations so a patch cannot bridge across a contour bend.
    ys = sorted(set([row[0] for row in stations] + [s[0] for s in sections
                    if stations[0][0] < s[0] < stations[-1][0]]))
    rows = []
    for y in ys:
        for a, b in zip(stations, stations[1:]):
            if a[0] <= y <= b[0]:
                t = (y - a[0]) / (b[0] - a[0])
                rows.append((y, a[1] * (1-t) + b[1]*t, a[2]*(1-t) + b[2]*t))
                break
    verts = [skin_point(sections, y, lo + (hi-lo)*i/columns, offset)
             for y, lo, hi in rows for i in range(columns + 1)]
    n = columns + 1
    faces = [(j*n+i, (j+1)*n+i, (j+1)*n+i+1, j*n+i+1)
             for j in range(len(rows)-1) for i in range(columns)]
    return mesh(name, verts, faces, mat, smooth=True, parent=root)


def window(name, sections, y0, y1, low, high, mats, root, side=1):
    def angles(a, b):
        return (a, b) if side == 1 else (math.pi-b, math.pi-a)
    lo, hi = angles(low-.025, high+.025)
    skin_patch(name+' seal', sections, [(y0-.025,lo,hi),(y1+.025,lo,hi)], mats['rubber'], root)
    lo, hi = angles(low, high)
    skin_patch(name+' glass', sections, [(y0,lo,hi),(y1,lo,hi)], mats['glass'], root, .026)


def fin(name, outline, thickness, mat, root):
    """Solid vertical surface from (y,z) points, centred on the aircraft."""
    n = len(outline)
    verts = [(x,y,z) for x in (-thickness/2, thickness/2) for y,z in outline]
    faces = [tuple(reversed(range(n))), tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh(name, verts, faces, mat, bevel=min(.025, thickness*.12), parent=root)


def wing(name, stations, mat, root, side=1):
    """Closed rounded leading edges and thin trailing edges, cosmetic airfoil only.

    Stations are (span, leading-Y, trailing-Y, height-Z, maximum thickness).
    """
    samples = 18
    us = [(1-math.cos(math.pi*i/samples))/2 for i in range(samples+1)]
    profile = [(u,1) for u in us] + [(u,-1) for u in reversed(us[1:-1])]
    verts = []
    for x, leading, trailing, z, thickness in stations:
        for u, sign in profile:
            shape = 5 * (.2969*math.sqrt(u)-.126*u-.3516*u*u+.2843*u**3-.1036*u**4)
            verts.append((side*x, leading+(trailing-leading)*u, z+sign*thickness*shape))
    n = len(profile)
    faces = [tuple(reversed(range(n)))]
    faces += [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
              for j in range(len(stations)-1) for i in range(n)]
    faces.append(tuple((len(stations)-1)*n+i for i in range(n)))
    return mesh(name,verts,faces,mat,smooth=True,parent=root)


def rotor(name, position, radius, count, mats, root, plane='z', phase=0, chord=.32, berp=False, angles=None):
    pivot = empty(name, position, root)
    def point(x,y,z):
        return (x,y,z) if plane=='z' else (z,x,y) if plane=='x' else (x,z,y)
    cylinder(name+' hub',point(0,0,-.06),point(0,0,.06),chord*.9,mats['metal'],24,parent=pivot)
    for i in range(count):
        angle = phase + (angles[i] if angles else math.tau*i/count)
        ca,sa = math.cos(angle),math.sin(angle)
        outline = [(radius*.10,-chord*.32),(radius*.22,-chord*.5),
                   (radius*.89,-chord*.50),(radius,-chord*(.8 if berp else .32)),
                   (radius,chord*(.55 if berp else .32)),(radius*.88,chord*.50),
                   (radius*.22,chord*.50),(radius*.1,chord*.32)]
        verts = [point(x*ca-y*sa,x*sa+y*ca,z)
                 for z in (-chord*.035,chord*.035) for x,y in outline]
        n=len(outline)
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces += [(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)]
        mesh(name+f' blade {i+1}',verts,faces,mats['carbon'],parent=pivot)
        cylinder(name+f' root link {i}', point(ca*.10,sa*.10,-.04),
                 point(ca*radius*.15,sa*radius*.15,-.04),chord*.10,mats['metal'],12,parent=pivot)
    return pivot


def ring_x(name, centre, inner, outer, depth, mat, root):
    x,y,z=centre
    n=48
    verts=[(x+dx,y+r*math.cos(i*math.tau/n),z+r*math.sin(i*math.tau/n))
           for dx,r in [(-depth/2,inner),(-depth/2,outer),(depth/2,inner),(depth/2,outer)]
           for i in range(n)]
    faces=[]
    for i in range(n):
        j=(i+1)%n
        faces += [(i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),
                  (i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)]
    return mesh(name,verts,faces,mat,smooth=True,parent=root)


def wheel(name, position, radius, width, mats, root):
    x,y,z=position
    cylinder(name+' tyre',(x-width/2,y,z),(x+width/2,y,z),radius,mats['rubber'],32,parent=root)
    for sign in (-1,1):
        a=x+sign*(width/2+.004)
        cylinder(name+' hub',(a,y,z),(a+sign*.025,y,z),radius*.52,mats['metal'],24,parent=root)


def gear(name, attach, foot, radius, mats, root, double=False):
    cylinder(name+' strut',attach,foot,.055 if radius<.5 else .13,mats['metal'],16,parent=root)
    x,y,z=foot
    cylinder(name+' sleeve',attach,Vector(attach).lerp(Vector(foot),.6),.085 if radius<.5 else .19,mats['panel'],16,parent=root)
    if double:
        for side in (-1,1):wheel(name+str(side),(x+side*radius*.48,y,z),radius,radius*.58,mats,root)
    else:wheel(name,(x,y,z),radius,radius*.65,mats,root)


def roundel(position, radius, mats, root, side=1):
    x,y,z=position
    for depth,r,material in [(0,radius,mats['roundel_blue']),(.006,radius*.49,mats['marking_red'])]:
        a=x+side*depth
        cylinder('Low visibility roundel',(a,y,z),(a+side*.005,y,z),r,material,32,parent=root)


def extra_material(name, colour, roughness=.55):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    mat.diffuse_color=(*colour,1)
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*colour,1)
    shader.inputs['Roughness'].default_value=roughness
    return mat


def aircraft_materials(mats):
    return {**mats,'white':extra_material('Airframe warm white',(.80,.82,.81),.4),
            'roundel_blue':extra_material('Muted RAF blue',(.09,.16,.23),.6)}

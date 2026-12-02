"""Closed cosmetic projectile surfaces, not functional engineering geometry."""
import math

from apache_primitives import cylinder, mesh, sphere
from crewed_surfaces import fuselage


def shell(name, stations, mat, root, x=0, z=0):
    obj = fuselage(name, [(y,r,z,r) for y,r in stations], mat, root, 48)
    obj.location.x = x
    return obj


def band(name, y, length, radius, mat, root):
    return cylinder(name,(0,y-length/2,0),(0,y+length/2,0),radius,mat,48,parent=root)


def fins(name, outline, mat, root, count=4, phase=math.pi/4, thickness=.004, x=0, z=0):
    """Decorative fins from axial-Y/radius outline. No aerodynamic calculations."""
    for i in range(count):
        angle=phase+math.tau*i/count
        ca,sa=math.cos(angle),math.sin(angle)
        verts=[(x+r*ca-t*sa,y,z+r*sa+t*ca) for t in (-thickness/2,thickness/2) for y,r in outline]
        n=len(outline)
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces += [(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
        mesh(name,verts,faces,mat,bevel=thickness*.15,parent=root)


def join_lines(rows, radius, mats, root):
    for y in rows:
        band('Fine exterior joint',y,.002,radius+.0005,mats['seam'],root)
        for i in range(8):
            a=math.tau*i/8
            sphere('Flush fastener',(math.cos(a)*(radius+.0008),y+.005,math.sin(a)*(radius+.0008)),
                   (.0014,.0014,.0014),mats['metal'],root,12,6)


def aft_face(y, radius, mats, root):
    band('Aft rim',y-.008,.016,radius,mats['metal'],root)
    band('Closed dark aft recess',y+.001,.002,radius*.77,mats['dark'],root)

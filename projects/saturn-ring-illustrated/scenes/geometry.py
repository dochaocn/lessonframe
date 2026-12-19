from components.planet_art import planet_surface
from components.black_hole import disk_project,orbit
from components.drawing import poly
import math
import manimgx as m
WARM=[(1.24,1.41,"#95816B","#B6A189"),(1.42,1.73,"#BA9E78","#D5B98F"),(1.745,1.86,"#CAAF8D","#DFC3A0"),(1.89,2.07,"#AC947C","#CEB397"),(2.08,2.20,"#76695F","#B4A58F")]
def hemispheres(x,y,r,b,twist=0):
    """Orthographic projected annulus, painter order back/body/near. Angle b in degrees."""
    k=max(.0026,abs(math.sin(math.radians(b))))
    back=m.VGroup(); front=m.VGroup()
    for side,grp,idx in [(0,back,2),(math.pi,front,3)]:
        for row in WARM:
            a0,a1,col=row[0]*r,row[1]*r,row[idx]
            def at(rad,a):
                a,b,_=disk_project(rad,a,k)
                return (a,b)
            angles=[side+i*math.pi/45 for i in range(46)]
            shell=[at(a1,a) for a in angles]+[at(a0,a) for a in reversed(angles)]
            grp.add(poly(shell,col,col,1.7))
            grp.add(orbit(0,0,(a1+a0)/2,k,side,side+math.pi,"#DAC3A2" if idx==3 else "#AD967B",.9))
            grp.add(orbit(0,0,a1,k,side,side+math.pi,"#E4CCB0" if idx==3 else "#B8A389",1.2))
        if twist:
            grp.rotate(twist,about_point=m.ORIGIN)
        grp.shift([x,y,0])
    return back,front

def world(x,y,r,b,twist=0):
    back,front=hemispheres(x,y,r,b,twist)
    body=planet_surface(x,y,r,'saturn',.93)
    if twist: body.rotate(twist)
    return back,body,front

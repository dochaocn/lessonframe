import math
import numpy as np
import manimgx as m
from components.astronomy import rim_stars, station, satellite
from components.orbital_art import relief_earth
from components.classroom import THEME as T, watermark
from components.drawing import p, arrow, disc, ring, dash, plate
from components.curves import parametric
from components.lesson import Shot, shots
from styles.art import material_fill
from functools import lru_cache

W="#F4F3EA"; A="#61E6E3"; Y="#FFCA78"; M="#A3AFCE"; V="#B8A8FC"; GRID="#3B5378"
tau=math.tau
def txt(s,x,y,size=30,c=W,b=False):
    return m.Text(s,font=T.font,font_size=size,color=c,weight=m.BOLD if b else m.NORMAL).move_to(p(x,y))
def ln(a,b,c=GRID,w=3):
    return m.Line(p(*a),p(*b),color=c,stroke_width=w)
def xy(x,y,r,a):
    return (x+r*math.cos(a),y+r*math.sin(a))
def orbit(x,y,r,a=0,b=tau):
    return parametric(lambda t: xy(x,y,r,a+(b-a)*t),n=100)
def path(f,c=A,w=3):
    o=parametric(f,n=120); o.set_stroke(c,width=w); return o
def move(obj,track):
    return m.MoveAlongPath(obj,track,rate_func=m.linear)
def show(*items):
    return tuple(m.FadeIn(z) for z in items)
def dots(x,y,r=.065,c=A):
    return m.VGroup(ring(x,y,r*1.65,c,2,.52),disc(x,y,W,r*.40),ring(x,y,r,c,3))
def label(s,x,y,size=27,c=M):
    return txt(s,x,y,size,c)
def space(sc,title,tag="示意 · 尺度不按比例"):
    sc.add(rim_stars(),watermark(),txt(title,0,2.88,37,W,True),txt(tag,4.78,3.54,18,V),
           ln((-6.16,2.41),(6.16,2.41),GRID,1.5),ln((-6.16,2.41),(-5.35,2.41),V,5))
def globe(x,y,r):
    o=relief_earth(380); o.width=2.24*r
    return o.move_to(p(x,y))

@lru_cache(maxsize=3)
def _globe_pix(kind):
    n=300
    t=np.linspace(-1.09,1.09,n)
    x,y=np.meshgrid(t,-t); rr2=x*x+y*y; z=np.sqrt(np.maximum(0,1-rr2))
    # A fixed high-left key light. Height perturbations add a broad rim and fine roughness.
    base=np.maximum(0,.73*z-.47*x+.5*y)
    if kind=="moon":
        rgb0=np.array([56,49,55]); rgb1=np.array([232,210,171])
        for cx,cy,s in [(-.38,.30,.31),(.29,.11,.22),(.02,-.43,.19),(.59,.48,.095),(-.65,-.30,.12),(-.21,.61,.14)]:
            d=np.hypot(x-cx,y-cy)/s
            base-=.21*np.exp(-d*d*2)
            base+=.13*np.exp(-((d-1)*7)**2)*np.clip((x-cx-y+cy)*5,-1,1)
    elif kind=="earth":
        rgb0=np.array([13,28,73]); rgb1=np.array([28,176,243])
        base+=.082*np.sin(38*y+4*np.cos(8*x))*(.6+.4*np.sin(x*21))*np.maximum(0,z)**.8
        base+=.38*np.exp(-((np.sqrt(rr2)-.973)*45)**2)
    elif kind=="station":
        rgb0=np.array([43,51,70]); rgb1=np.array([197,227,239])
    a=np.clip(base,0,1)[...,None]
    rgb=np.clip(rgb0[None,None,:]+a*(rgb1-rgb0)[None,None,:],0,255).astype(np.uint8)
    alpha=np.clip((1-np.sqrt(rr2))*136+.5,0,1)*255
    return np.ascontiguousarray(np.dstack((rgb,alpha.astype(np.uint8))))
def sphere(x,y,r,kind="moon"):
    o=m.ImageMobject(_globe_pix(kind).copy())
    o.width=r*2.18
    return o.move_to(p(x,y))
def coast(x,y,r):
    # Stylized polar coast shapes, stable in the planet body frame.
    C="#66D4A9"
    outlines=[
      [(-.12,.88),(-.29,.76),(-.36,.57),(-.57,.62),(-.76,.42),(-.65,.31),(-.54,.08),(-.22,.05),(-.17,.31),(.02,.46),(.04,.66)],
      [(.27,.62),(.51,.62),(.66,.48),(.91,.33),(.93,.05),(.72,.03),(.58,-.19),(.36,-.03),(.18,.16),(.25,.40)],
      [(-.06,-.08),(-.24,-.22),(-.32,-.43),(-.13,-.56),(-.02,-.71),(.14,-.69),(.25,-.47),(.17,-.25)]]
    arr=[]
    for points in outlines:
        q=m.Polygon(*[p(x+r*a,y+r*b) for a,b in points],stroke_width=.8,color="#428A9A")
        material_fill(q,C,shades=["#9DE9AC",C,"#27746F"],direction=(-1,1,0),opacity=.85)
        arr.append(q)
    return m.VGroup(*arr)
def vehicle(x,y,s=.31,tilt=0):
    # Native shaded metal bus and paired folded-panel surfaces.
    pts=[(-.37,.36),(.28,.36),(.45,.21),(.45,-.21),(.27,-.36),(-.37,-.36)]
    bus=m.Polygon(*[p(a*s,b*s) for a,b in pts],stroke_width=1.4,color="#B8E0F1")
    material_fill(bus,"#819DCA",shades=["#F6F9F3","#9FBCD7","#495B81"],direction=(-1,1,0))
    a=[ln((-.78*s,0),(.78*s,0),"#9CB5CC",3),bus]
    for j in [-1,1]:
        u=j*.83*s
        cell=m.RoundedRectangle(width=.65*s,height=.47*s,corner_radius=.063*s,stroke_width=1.55,color="#7FADF2").move_to(p(u,0))
        material_fill(cell,"#35528D",shades=["#729ED8","#405A9F","#21294E"],direction=(-1,1,0))
        a.append(cell)
        for f in (-.20,0,.20):
            a.append(ln((u+f*s,-.20*s),(u+f*s,.20*s),"#698DCA",.7))
    a.extend([ln((-.31*s,.255*s),(.25*s,.255*s),Y,3.3),ln((-.31*s,-.24*s),(.25*s,-.24*s),"#AD7548",2.6),disc(.19*s,-.12*s,Y,.071*s),disc(-.12*s,.075*s,"#EFB97F",.145*s)])
    return m.VGroup(*a).rotate(tilt,about_point=p(0,0)).shift(p(x,y))
def panel(sc,headline,main,sub,y=.35):
    w=5.15; x=3.69
    q=m.RoundedRectangle(width=w,height=1.40,corner_radius=.19,stroke_width=1.1,color=GRID).move_to(p(x,y))
    material_fill(q,"#142237",shades=["#1D304B","#142237","#0B1828"],direction=(-.6,1,0),opacity=.96)
    sc.add(q,txt(headline,x,y+.46,21,V),txt(main,x,y+.03,35,W,True),txt(sub,x,y-.47,21,M))
def run(sc,*animations):
    data=shots()
    for j,anims in enumerate(animations,1):
        t=Shot(sc,data["beat_%02d"%j])
        for fn in anims: t.play("demonstrate",*fn())
        t.finish()


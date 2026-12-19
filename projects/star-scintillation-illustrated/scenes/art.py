import math
import numpy as np
from functools import lru_cache
import manimgx as m
from components.classroom import THEME,watermark
from components.astronomy import rim_stars
from components.orbital_art import relief_earth
from components.drawing import p,line,dot,ring,disc,arrow,panel,polyline,dash
from components.lesson import Shot,shots
from styles.art import material_fill
G="#FFD580";C="#72DEEA";V="#C8BAFC";W=THEME.ink;M=THEME.muted;L="#3E527A"; O="#FF9477"
GROUP=m.VGroup
def txt(s,x,y,n=27,c=W,b=False,w=None):
    t=m.Text(s,font=THEME.font,font_size=n,color=c,weight=m.BOLD if b else m.NORMAL)
    if w and t.width>w:t.scale(w/t.width)
    return t.move_to(p(x,y))
def hdr(sc,topic,tag):
    mark=txt(tag,0,3.53,19,V)
    mark.shift((6.16-mark.get_right()[0])*m.RIGHT)
    sc.add(rim_stars(seed=96),watermark(),mark,txt(topic,0,2.76,42,W,True,12),line((-6.16,2.30),(6.16,2.30),L,2.0))
def rgb(h):
    return np.array(list(bytes.fromhex(h[1:])),float)
@lru_cache(maxsize=18)
def surface(tone,kind):
    N=244
    x,y=np.meshgrid((np.arange(N)+.5)/N*2.18-1.09,(np.arange(N)+.5)/N*2.18-1.09)
    z=np.sqrt(np.maximum(0,1-x*x-y*y)); theta=np.arctan2(y,x); r=np.hypot(x,y)
    edge=1+(.055*np.cos(3*theta+.35)+.032*np.sin(5*theta))*(kind=="rock")
    light=np.clip(-.49*x-.52*y+.70*z,0,1)
    grain=np.sin(20*x+8*np.cos(11*y))*np.sin(14*y+4*np.cos(17*x))
    fine=np.sin(68*x+9*np.cos(28*y))*np.cos(62*y+6*z)
    belt=np.sin(14*y+4*x*x+1.4*grain)
    power=light**(.57 if kind=="star" else .87)
    a,b,c=map(rgb,tone)
    pix=c+(b-c)*power[...,None]+(a-b)*power[...,None]**2.5
    tex=grain*(11 if kind!="planet" else 5)+fine*(5 if kind!="planet" else 3)+belt*(11 if kind=="planet" else 1.5)
    rim=np.exp(-((r-edge+.025)/.034)**2)*(0.16+0.58*light)
    pix+=tex[...,None]+(rim[...,None]*np.array([32,48,64]))
    rgb8=np.zeros((N,N,4),dtype=np.uint8)
    rgb8[:,:,:3]=np.clip(pix,0,255)
    rgb8[:,:,3]=np.clip((edge-r)*N/2.18+.53,0,1)*255
    return rgb8
def ball(x,y,r,sh=None,kind="star"):
    sh=sh or ["#FFF9D9","#F6BE55","#883A50"]
    o=m.ImageMobject(surface(tuple(sh),kind))
    o.width=r*2.18
    o.move_to(p(x,y))
    return GROUP(*(ring(x,y,r*a,sh[1],w,op) for a,w,op in [(1.13,2,.40),(1.35,2.8,.22),(1.58,2,.13)]),o)
def gline(a,b,c=G):
    return GROUP(line(a,b,c,13).set_stroke(opacity=.10),line(a,b,c,7).set_stroke(opacity=.23),line(a,b,c,2.15))
def world(x,y,r):
    o=relief_earth(290);o.width=2.24*r
    return o.move_to(p(x,y))
def tip(a,b,c=C,n=3.5):return arrow(a,b,c,n)
def q(sc):return Shot(sc,shots()["view"])
def card(key,value,x,y,c=G,w=4.8):
    return GROUP(panel(x,y,w,.90,opacity=.62),txt(key,x,y+.21,20,V,w=w-.3),txt(value,x,y-.14,28,c,True,w-.3))

def scope(x,y,s=1,a=0):
    op=GROUP()
    for off,w,h,cc in [(0,1.84,.59,["#CFE8F9","#719AC3","#233454"]),(.86,.68,.35,["#99B8D8","#526E95","#202A47"]),(-.74,.29,.65,["#FFF2B8","#C0976E","#433B53"])]:
        o=m.RoundedRectangle(width=w,height=h,corner_radius=.08).move_to(p(off,0)).set_stroke(width=0)
        material_fill(o,cc[1],shades=cc,direction=(.5,-1,0));op.add(o)
    op.add(ball(-.94,0,.21,["#BDEEFF","#5F9CB6","#292E57"],"planet").stretch(.48,0,about_point=p(-.94,0)),
           line((-.62,.23),(.84,.23),"#E6F3FD",2.3).set_stroke(opacity=.8),line((-.47,-.256),(.63,-.256),"#42658C",2))
    return op.rotate(a,about_point=p(0,0)).scale(s,about_point=p(0,0)).shift(p(x,y))
def layer(x,y,w=.82,h=1.65):
    o=m.RoundedRectangle(width=w,height=h,corner_radius=.13).move_to(p(x,y)).set_stroke("#7695C7",width=1.3,opacity=.68)
    material_fill(o,"#374E76",shades=["#557AA2","#33496E","#202541"],opacity=.56)
    return GROUP(o,line((x-w*.38,y+h*.42),(x+w*.33,y+h*.42),"#9FB4DA",1.5).set_stroke(opacity=.65))
def meter(x,y,w=3.67):
    a=x-w/2+.10;b=w-.20
    body=panel(x,y,w,.26,opacity=.72);fill=line((a,y),(a+b*.59,y),G,7)
    def run(f):return m.UpdateFromAlphaFunc(fill,lambda ob,t:ob.put_start_and_end_on(p(a,y),p(a+b*f(t),y)),rate_func=m.linear)
    return GROUP(body,fill,txt("收光量 · 同一尺度",x,y-.39,20,M)),run
def swing(t):return .59+.27*math.sin(4.3*math.pi*t)
def path(t,i):
    f=math.sin(3.1*math.pi*t+.22);return (.147+.265*(.5+.5*f))*(i-2)+.23*math.sin(2.8*math.pi*t)
def shell(x,y,r):
    return GROUP(ring(x,y,r*1.06,C,3,.56),ring(x,y,r*1.16,V,2,.36),world(x,y,r))

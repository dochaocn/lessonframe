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

RED=["#FFECBF","#F68164","#62243F"]; BLUE=["#F8FDFF","#77AEF1","#253A84"]; CREAM=["#FFF9D4","#F6D385","#9A5753"]
SPECT=["#554ACC","#435ACA","#5199E7","#45B8CA","#56D1A2","#91CA69","#D6C65C","#F4BB64","#EF8C63","#D25272"]
def band(x,y,w,h=.27,mode=0):
    g=GROUP()
    for i,c in enumerate(SPECT):
        strength=max(.24,.38+i*.064) if mode==-1 else (1-.52*i/9 if mode==1 else 1)
        g.add(m.Rectangle(width=w/len(SPECT)+.006,height=h,fill_color=c,fill_opacity=strength,stroke_width=0).move_to(p(x-w/2+(i+.5)*w/len(SPECT),y)))
    return g
def spectrum(T,c):
    def B(a):return (1000/a)**5/math.expm1(1.4388e7/(a*T))
    peak=B(2.897771955e6/T)
    points=[(-4.65+9.12*i/120,-1.30+2.56*B(200+850*i/120)/peak) for i in range(121)]
    return GROUP(polyline(points,c,10).set_stroke(opacity=.13),polyline(points,c,3.45))

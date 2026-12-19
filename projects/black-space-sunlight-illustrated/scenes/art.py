import math
import numpy as np
from functools import lru_cache
import manimgx as m
from components.classroom import THEME,watermark
from components.astronomy import rim_stars
from components.orbital_art import relief_earth
from components.solar_art import photosphere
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
    if sh is None and kind == "star":
        return photosphere(x,y,r,n=315)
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

def eye(x,y):
    return GROUP(ring(x,y,.24,C,3,.7),ball(x,y,.113,["#C5F8FF","#4CB2DC","#1C2952"],"planet"),txt("侧面观察",x,y-.44,21,C,True))
def source(last=4.9):
    return GROUP(ball(-4.92,.52,.57),*(gline((-4.27,.52+k),(last,.52+k),G) for k in (-.17,0,.17)))
def gas(x,y):
    body=m.RoundedRectangle(width=2.11,height=1.77,corner_radius=.18).move_to(p(x,y)).set_stroke("#6197C7",width=1.6,opacity=.62)
    material_fill(body,"#203354",shades=["#456788","#2A476D","#19213F"],opacity=.57,direction=(.43,-1,0))
    g=GROUP(body,line((x-.85,y+.79),(x+.89,y+.79),"#7DABD4",2).set_stroke(opacity=.6))
    for i in range(34):
        a=i*2.39996;r=.14+(i%13)/14
        g.add(dot(x+r*.95*math.cos(a),y+r*.79*math.sin(a),C,.014+(i%3)*.013).set_opacity(.28+i%5*.103))
    return g

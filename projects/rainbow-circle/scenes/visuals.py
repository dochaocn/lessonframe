"""LessonFrame theme, sky geometry, and a physically traced primary-rainbow ray."""
import json
import math
import os
import sys
import random

import manimgx as m
import numpy as np
from components.classroom import watermark
from styles.classroom import theme_for,layout_for

T=theme_for(os.environ.get("VIDEO_STYLE","dark"))
FG,MUTED,AQUA,GOLD,EDGE=T.ink,T.muted,T.primary,T.accent,T.line
RED="#FF747A"; VIOLET="#AD8AFF"; SUN="#FFDF94"
SPECTRUM=[RED,"#FFA05F","#F4D767","#A3DD79","#55CFCB","#6E9DFF",VIOLET]
FONT=T.font if sys.platform=="darwin" else "Noto Sans CJK SC"
m.config.background_color=T.background

def p(x,y):return np.array([float(x),float(y),0.])
def txt(s,x,y,size=30,c=FG):return m.Text(s,font=FONT,font_size=size,color=c).move_to(p(x,y))
def line(a,b,c=EDGE,w=2):return m.Line(p(*a),p(*b),color=c,stroke_width=w)
def dot(x,y,c=AQUA,r=.053):return m.Dot(p(x,y),color=c,radius=r)
def arc(x,y,r,a0,a1,c,w=4.8):
    a=m.VMobject(color=c,stroke_width=w)
    a.set_points_as_corners([p(x+r*math.cos(t),y+r*math.sin(t)) for t in np.linspace(a0,a1,88)])
    return a
def path(points,c,w=4.2):
    a=m.VMobject(color=c,stroke_width=w)
    a.set_points_as_corners([p(*v) for v in points]);return a
def box(x,y,w,h,fill=T.surface,c=EDGE,opacity=.37):
    return m.RoundedRectangle(width=w,height=h,corner_radius=.17,fill_color=fill,fill_opacity=opacity,stroke_width=1.4,color=c).move_to(p(x,y))
def sky(x,y,w,h):
    a=box(x,y,w,h,"#142C50",EDGE,.75)
    g=m.VGroup(a); rng=random.Random(17)
    for _ in range(int(10*w)):
        xx=x+rng.uniform(-w*.45,w*.45); yy=y+rng.uniform(-h*.40,h*.40)
        g.add(dot(xx,yy,rng.choice(["#2A4D70","#355B85","#3F6994"]),rng.uniform(.008,.028)))
    return g
def ui(scene,i,title):
    h=m.config.frame_height; yy=(.5-layout_for(m.config.frame_width,h).title[0])*h
    scene.add(watermark(),txt(f"{i:02} / 06",5.78,yy,21,MUTED),txt(title,0,2.87,42),
              line((-6.16,2.46),(6.16,2.46),EDGE,1.4),line((-6.16,2.46),(-6.16+12.32*i/6,2.46),AQUA,2.4),
              line((-6.16,-2.12),(6.16,-2.12),EDGE,1.1))
def rainbow(x,y,r,horizon=None,gap=.043,width=4.9):
    bands=m.VGroup()
    for i,col in enumerate(SPECTRUM):
        rad=r-i*gap
        if horizon is None: angles=(0,math.tau)
        else:
            z=(horizon-y)/rad
            if z>=1: continue
            if z<=-1: angles=(0,math.tau)
            else: angles=(math.asin(z),math.pi-math.asin(z))
        bands.add(arc(x,y,rad,*angles,col,width))
    return bands
def ground(x,y,w,h):
    return m.VGroup(m.Rectangle(width=w,height=h,color="#25344C",fill_color="#1B3044",fill_opacity=1,stroke_width=0).move_to(p(x,y-h/2)),
      line((x-w/2,y),(x+w/2,y),"#6190AD",1.8))
def eye(x,y,s=.32):
    return m.VGroup(arc(0,-.19,.31,.66,2.49,FG,2.4),arc(0,.19,.31,3.8,5.63,FG,2.4),
                    dot(0,0,AQUA,.070)).scale(s/.32).shift(p(x,y))
def sun(x,y,r=.31):
    g=m.VGroup(m.Circle(radius=r,color=SUN,fill_color=SUN,fill_opacity=.82).move_to(p(x,y)))
    for a in np.linspace(0,math.tau,9,endpoint=False):
        g.add(line((x+1.15*r*math.cos(a),y+1.15*r*math.sin(a)),(x+1.52*r*math.cos(a),y+1.52*r*math.sin(a)),SUN,2))
    return g
def arrow(a,b,c=AQUA):
    return m.Arrow(p(*a),p(*b),color=c,buff=0,stroke_width=3.0)
def ray(n):
    """Analytic stationary primary ray in a unit spherical-drop section."""
    def refract(i,N,eta):
        c=-float(np.dot(i,N)); return eta*i+(eta*c-math.sqrt(1-eta*eta*(1-c*c)))*N
    b=math.sqrt((4-n*n)/3)
    P=np.array([-math.sqrt(1-b*b),b])
    d=refract(np.array([1.,0.]),P,1/n)
    Q=P-2*float(np.dot(P,d))*d
    u=d-2*float(np.dot(d,Q))*Q
    S=Q-2*float(np.dot(Q,u))*u
    e=refract(u,-S,n)
    return (P,Q,S,e)
def params():return json.loads(os.environ["VIDEO_PARAMETERS"])

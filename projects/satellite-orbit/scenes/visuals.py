"""本课的轨道几何、示意图和主题。轨迹按两体模型而非贝塞尔猜测。"""
import math
import os
import random
import sys

import manimgx as m
import numpy as np

from components.classroom import watermark
from styles.classroom import layout_for, theme_for

T = theme_for(os.environ.get("VIDEO_STYLE", "dark"))
FG, MUTED, FLOW, GRAV, LINE = T.ink, T.muted, T.primary, T.accent, T.line
ORANGE = "#F49869"
BLUE = "#64AAFF"
FONT = T.font if sys.platform == "darwin" else "Noto Sans CJK SC"
m.config.background_color = T.background

def p(x,y):
    return np.array([float(x),float(y),0.])
def txt(s,x,y,size=30,c=FG):
    return m.Text(s,font=FONT,font_size=size,color=c).move_to(p(x,y))
def line(a,b,c=LINE,w=2):
    return m.Line(p(*a),p(*b),color=c,stroke_width=w)
def dot(x,y,c=FLOW,r=.058):
    return m.Dot(p(x,y),color=c,radius=r)
def ring(x,y,r,c=BLUE,w=2,opacity=1):
    return m.Circle(radius=r,color=c,stroke_width=w,stroke_opacity=opacity).move_to(p(x,y))
def box(x,y,w,h,c=T.surface,s=LINE,opacity=.36):
    return m.RoundedRectangle(width=w,height=h,corner_radius=.18,color=s,stroke_width=1.4,
                              fill_color=c,fill_opacity=opacity).move_to(p(x,y))
def vec(a,b,c):
    return m.Arrow(p(*a),p(*b),color=c,buff=0,stroke_width=4.0)
def curve(points,c,w=3.5):
    ob=m.VMobject(color=c,stroke_width=w)
    ob.set_points_as_corners([p(*xy) for xy in points])
    return ob
def blank_stars():
    rng=random.Random(15)
    return m.VGroup(*[dot(rng.uniform(-6.13,6.13),rng.uniform(-2.02,2.36),
                           rng.choice(["#18263B","#273D57","#2C496A"]),rng.uniform(.007,.016)) for _ in range(48)])
def ui(scene,n,head):
    h=m.config.frame_height
    y=(.5-layout_for(m.config.frame_width,h).title[0])*h
    scene.add(blank_stars(),watermark(),
      txt(f"{n:02} / 06",5.79,y,21,MUTED),txt(head,0,2.89,42),
      line((-6.17,2.49),(6.17,2.49),LINE,1.4),line((-6.17,2.49),(-6.17+12.34*n/6,2.49),FLOW,2.4),
      line((-6.17,-2.11),(6.17,-2.11),LINE,1.1))
def earth(x,y,r):
    disk=m.Circle(radius=1,color="#76AFFF",stroke_width=3.1,fill_color="#18508C",fill_opacity=1)
    lands=[]
    for pts in [
        [(-.83,.42),(-.62,.65),(-.36,.76),(-.17,.67),(-.20,.53),(-.38,.41),(-.31,.28),(-.43,.18),(-.54,.26),(-.73,.28),(-.83,.32)],
        [(-.44,.11),(-.23,.12),(-.03,-.05),(-.15,-.21),(-.24,-.48),(-.38,-.64),(-.44,-.49),(-.39,-.25),(-.51,-.06)],
        [(.05,.43),(.20,.66),(.60,.65),(.84,.42),(.77,.30),(.53,.24),(.48,.12),(.31,.25),(.17,.14),(.07,.29)],
        [(.03,.08),(.25,.18),(.43,.01),(.29,-.13),(.22,-.37),(.07,-.32),(-.04,-.11)],
        [(.53,-.31),(.71,-.29),(.82,-.39),(.71,-.57),(.51,-.57),(.45,-.43)]
    ]:
        lands.append(m.Polygon(*[p(*pt) for pt in pts],color="#67C5AC",fill_color="#67C5AC",fill_opacity=.8,stroke_width=1.15))
    glow=ring(0,0,1.055,"#468BD5",4,.29)
    g=m.VGroup(glow,disk,*lands)
    return g.scale(r).shift(p(x,y))
def sat(x,y,s=1,c=FLOW):
    hull=m.RoundedRectangle(width=.23,height=.28,corner_radius=.035,color=FG,fill_color="#C7E3EF",fill_opacity=1,stroke_width=1.6)
    body=[hull,line((-.45,0),(.45,0),FG,1.5)]
    for x1 in (-.32,.32):
        a=m.Rectangle(width=.29,height=.16,color=c,fill_color="#274B78",fill_opacity=1,stroke_width=1.6).move_to(p(x1,0))
        body.extend([a,line((x1-.04,-.07),(x1-.04,.07),c,.8),line((x1+.04,-.07),(x1+.04,.07),c,.8)])
    return m.VGroup(*body).scale(s).move_to(p(x,y))
def params():
    import json
    return json.loads(os.environ["VIDEO_PARAMETERS"])
def circle_arc(cx,cy,r,phi,c=FLOW):
    return curve([(cx+r*math.sin(a),cy+r*math.cos(a)) for a in np.linspace(0,phi,120)],c)
def launch(cx,cy,R,r0,f,c):
    ecc=1-f*f; semi=r0*f*f
    contact=math.acos((1-semi/R)/ecc) if f<1 else math.tau
    points=[]
    for a in np.linspace(0,contact,148):
        r=semi/(1-ecc*math.cos(a))
        points.append((cx+r*math.sin(a),cy+r*math.cos(a)))
    return curve(points,c,4.3),points[-1]

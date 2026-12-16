"""本课图形：示意钟、坐标、教学版式。工程主题与安全区来自 LessonFrame。"""
import math
import os
import random
import sys
import numpy as np
import manimgx as m
from components.classroom import watermark
from styles.classroom import layout_for, theme_for

THEME = theme_for(os.environ.get("VIDEO_STYLE", "dark"))
FG, MUTED, FAR, NEAR, EDGE = THEME.ink, THEME.muted, THEME.primary, THEME.accent, THEME.line
TANGERINE = "#FF975E"
FONT = THEME.font if sys.platform == "darwin" else "Noto Sans CJK SC"
m.config.background_color = THEME.background

def p(x, y): return np.array([x,y,0.])
def txt(value, x, y, size=30, color=FG):
    return m.Text(value, font=FONT, font_size=size, color=color).move_to(p(x,y))
def seg(a,b,color=EDGE,w=2):
    return m.Line(p(*a),p(*b),color=color,stroke_width=w)
def spot(x,y,color=FAR,r=.055):
    return m.Dot(p(x,y),color=color,radius=r)
def box(x,y,w,h,c=THEME.surface,stroke=EDGE,opacity=.28):
    return m.RoundedRectangle(width=w,height=h,corner_radius=.17,color=stroke,stroke_width=1.4,
                              fill_color=c,fill_opacity=opacity).move_to(p(x,y))
def base(scene, n, heading):
    w,h=m.config.frame_width,m.config.frame_height
    layout=layout_for(w,h)
    y=(.5-layout.title[0])*h
    scene.add(watermark(),
              txt(f"{n:02} / 06",5.82,y,20,MUTED),
              txt(heading,0,2.88,43),
              seg((-6.19,2.49),(6.19,2.49),EDGE,1.4),
              seg((-6.19,2.49),(-6.19+12.38*n/6,2.49),FAR,2.3),
              seg((-6.19,-2.12),(6.19,-2.12),EDGE,1.1))
def circle(r,x,y,c,fill=0,w=2):
    return m.Circle(radius=r,color=c,stroke_width=w,fill_color=c,fill_opacity=fill).move_to(p(x,y))
def hole(x,y,scale=1):
    """投影环是课程图标，不代表时钟实验的物质分布或观测图。"""
    g=m.VGroup()
    rng=random.Random(85)
    for j in range(36):
        sx,sy=rng.uniform(-2.5,2.5),rng.uniform(-1.4,1.4)
        if sx*sx+sy*sy>.42:
            g.add(spot(sx,sy,rng.choice(["#22394F","#39546B","#51657B"]),rng.uniform(.010,.022)))
    for k in range(12):
        r=1.10+k*.073
        oval=m.Ellipse(width=2*r,height=.39*r,color=["#A64C31","#E57340","#F3A563","#FFD99A"][min(3,(11-k)//3)],
                       stroke_width=(1.3+1.4*(1-k/12)))
        oval.rotate(.18)
        g.add(oval)
    g.add(m.Circle(radius=.78,fill_color="#050A12",color="#E59660",fill_opacity=1,stroke_width=1.6))
    arc=m.Arc(radius=.83,start_angle=.33,angle=2.23,color=TANGERINE,stroke_width=3.2)
    g.add(arc)
    return g.scale(scale).move_to(p(x,y))
def clock(x,y,c,r=.84):
    face=circle(r,x,y,c,0,2.5)
    marks=m.VGroup()
    for i in range(12):
        a=math.pi/2+i*math.tau/12
        inner=r*(.81 if i%3==0 else .87)
        outer=r*.93
        marks.add(seg((x+inner*math.cos(a),y+inner*math.sin(a)),
                      (x+outer*math.cos(a),y+outer*math.sin(a)),c,2.0 if i%3==0 else 1.2))
    hand=seg((x,y),(x,y+r*.70),c,4)
    return m.VGroup(face,marks,spot(x,y,c,.049)),hand
def number(x,y,c):
    return m.DecimalNumber(0, num_decimal_places=0, font_size=44, color=c, group_with_commas=False,
                           edge_to_fix=m.RIGHT).move_to(p(x,y))
def rate(r):
    return math.sqrt(1-1/r)
def params():
    import json
    return json.loads(os.environ["VIDEO_PARAMETERS"])

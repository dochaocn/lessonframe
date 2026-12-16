"""本课的轨道几何、示意图和主题。轨迹按两体模型而非贝塞尔猜测。"""
import os
import sys

import manimgx as m

from components.astronomy import earth, satellite as sat, circle_arc, launch, blank_stars
from components.drawing import p, polyline as curve, line, dot as point, ring as circle, panel, arrow
from components.classroom import watermark
from styles.classroom import layout_for, theme_for

T = theme_for(os.environ.get("VIDEO_STYLE", "dark"))
FG, MUTED, FLOW, GRAV, LINE = T.ink, T.muted, T.primary, T.accent, T.line
ORANGE = "#F49869"
BLUE = "#64AAFF"
FONT = T.font if sys.platform == "darwin" else "Noto Sans CJK SC"
m.config.background_color = T.background

def txt(s,x,y,size=30,c=FG):
    return m.Text(s,font=FONT,font_size=size,color=c).move_to(p(x,y))
def dot(x,y,c=FLOW,r=.058):
    return point(x,y,c,r)
def ring(x,y,r,c=BLUE,w=2,opacity=1):
    return circle(x,y,r,c,w,opacity)
def box(x,y,w,h,c=T.surface,s=LINE,opacity=.36):
    return panel(x,y,w,h,c,s,opacity,radius=.18)
def vec(a,b,c):
    return arrow(a,b,c,4.0)
def ui(scene,n,head):
    h=m.config.frame_height
    y=(.5-layout_for(m.config.frame_width,h).title[0])*h
    scene.add(blank_stars(),watermark(),
      txt(f"{n:02} / 06",5.79,y,21,MUTED),txt(head,0,2.89,42),
      line((-6.17,2.49),(6.17,2.49),LINE,1.4),line((-6.17,2.49),(-6.17+12.34*n/6,2.49),FLOW,2.4),
      line((-6.17,-2.11),(6.17,-2.11),LINE,1.1))
def params():
    import json
    return json.loads(os.environ["VIDEO_PARAMETERS"])

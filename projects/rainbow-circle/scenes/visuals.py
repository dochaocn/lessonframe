"""LessonFrame theme, sky geometry, and a physically traced primary-rainbow ray."""
import json
import os
import sys

import manimgx as m
from components.optics import sky, rainbow, ground, eye, sun, ray, arc, RED, VIOLET, SUN
from components.drawing import p, line, dot, panel as box, polyline, arrow as vector
from components.classroom import watermark
from styles.classroom import theme_for,layout_for

T=theme_for(os.environ.get("VIDEO_STYLE","dark"))
FG,MUTED,AQUA,GOLD,EDGE=T.ink,T.muted,T.primary,T.accent,T.line
FONT=T.font if sys.platform=="darwin" else "Noto Sans CJK SC"
m.config.background_color=T.background

def txt(s,x,y,size=30,c=FG):return m.Text(s,font=FONT,font_size=size,color=c).move_to(p(x,y))
def path(points,c,w=4.2):
    return polyline(points,c,w)
def ui(scene,i,title):
    h=m.config.frame_height; yy=(.5-layout_for(m.config.frame_width,h).title[0])*h
    scene.add(watermark(),txt(f"{i:02} / 06",5.78,yy,21,MUTED),txt(title,0,2.87,42),
              line((-6.16,2.46),(6.16,2.46),EDGE,1.4),line((-6.16,2.46),(-6.16+12.32*i/6,2.46),AQUA,2.4),
              line((-6.16,-2.12),(6.16,-2.12),EDGE,1.1))
def arrow(a,b,c=AQUA):
    return vector(a,b,c,3.0)
def params():return json.loads(os.environ["VIDEO_PARAMETERS"])

"""本课图形：示意钟、坐标、教学版式。工程主题与安全区来自 LessonFrame。"""
import math
import os
import sys
import manimgx as m
from components.black_hole import hole, clock
from components.drawing import p, line, panel, dot
from components.classroom import watermark
from styles.classroom import layout_for, theme_for

THEME = theme_for(os.environ.get("VIDEO_STYLE", "dark"))
FG, MUTED, FAR, NEAR, EDGE = THEME.ink, THEME.muted, THEME.primary, THEME.accent, THEME.line
TANGERINE = "#FF975E"
FONT = THEME.font if sys.platform == "darwin" else "Noto Sans CJK SC"
m.config.background_color = THEME.background

def txt(value, x, y, size=30, color=FG):
    return m.Text(value, font=FONT, font_size=size, color=color).move_to(p(x,y))
def seg(a,b,color=EDGE,w=2):
    return line(a,b,color,w)
def spot(x,y,color=FAR,r=.055):
    return dot(x,y,color,r)
def box(x,y,w,h,c=THEME.surface,stroke=EDGE,opacity=.28):
    return panel(x,y,w,h,c,stroke,opacity)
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
def number(x,y,c):
    return m.DecimalNumber(0, num_decimal_places=0, font_size=44, color=c, group_with_commas=False,
                           edge_to_fix=m.RIGHT).move_to(p(x,y))
def rate(r):
    return math.sqrt(1-1/r)
def params():
    import json
    return json.loads(os.environ["VIDEO_PARAMETERS"])

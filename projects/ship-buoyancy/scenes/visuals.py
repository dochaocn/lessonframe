"""本课图形，只使用 ManimGX 向量图和 LessonFrame 共用布局。"""
import json
import math
import os
import sys

import manimgx as m
from components.buoyancy import water, block, cargo, ship, shell, displacement
from components.drawing import p, poly, rect, line as seg, panel as card, dot as point
from components.classroom import watermark
from styles.classroom import layout_for, theme_for

T=theme_for(os.environ.get("VIDEO_STYLE","dark"))
FG,MUTED,AQUA,GOLD,EDGE=T.ink,T.muted,T.primary,T.accent,T.line
WATER="#286BA6"
STEEL="#B8D1E1"
ORANGE="#FFA576"
FONT=T.font if sys.platform=="darwin" else "Noto Sans CJK SC"
m.config.background_color=T.background

def txt(s,x,y,size=30,c=FG):
    return m.Text(s,font=FONT,font_size=size,color=c).move_to(p(x,y))
def panel(x,y,w,h,c=T.surface,edge=EDGE,op=.46):
    return card(x,y,w,h,c,edge,op,stroke=1.6)
def dot(x,y,c=AQUA,r=.052): return point(x,y,c,r)
def arrow(a,b,c=AQUA,w=4.0):
    ax,ay=a;bx,by=b; dx,dy=bx-ax,by-ay
    d=math.hypot(dx,dy)
    if d<=0: raise ValueError("零力不画箭头")
    ux,uy=dx/d,dy/d
    tip=min(.16,d*.35); hw=tip*.44
    px,py=bx-ux*tip,by-uy*tip
    return m.VGroup(seg(a,(px,py),c,w),poly([(bx,by),(px-uy*hw,py+ux*hw),(px+uy*hw,py-ux*hw)],c,w=.2))
def ui(scene,n,head):
    y=(.5-layout_for(m.config.frame_width,m.config.frame_height).title[0])*m.config.frame_height
    scene.add(watermark(),txt(f"{n:02} / 07",5.79,y,21,MUTED),
       txt(head,0,2.89,42),
       seg((-6.16,2.49),(6.16,2.49),EDGE,1.4),seg((-6.16,2.49),(-6.16+12.32*n/7,2.49),AQUA,2.4),
       seg((-6.16,-2.12),(6.16,-2.12),EDGE,1.1))
def params():
    return json.loads(os.environ["VIDEO_PARAMETERS"])

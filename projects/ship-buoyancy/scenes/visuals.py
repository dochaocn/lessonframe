"""本课图形，只使用 ManimGX 向量图和 LessonFrame 共用布局。"""
import json
import math
import os
import sys

import manimgx as m
import numpy as np
from components.classroom import watermark
from styles.classroom import layout_for, theme_for

T=theme_for(os.environ.get("VIDEO_STYLE","dark"))
FG,MUTED,AQUA,GOLD,EDGE=T.ink,T.muted,T.primary,T.accent,T.line
WATER="#286BA6"
STEEL="#B8D1E1"
ORANGE="#FFA576"
FONT=T.font if sys.platform=="darwin" else "Noto Sans CJK SC"
m.config.background_color=T.background

def p(x,y): return np.array([float(x),float(y),0.])
def txt(s,x,y,size=30,c=FG):
    return m.Text(s,font=FONT,font_size=size,color=c).move_to(p(x,y))
def seg(a,b,c=EDGE,w=2):
    return m.Line(p(*a),p(*b),color=c,stroke_width=w)
def poly(points,c,fill=None,w=2,opacity=1):
    return m.Polygon(*[p(*u) for u in points],color=c,stroke_width=w,fill_color=fill or c,fill_opacity=opacity)
def rect(x,y,w,h,c=EDGE,fill=None,op=1,stroke=1.8):
    return m.Rectangle(width=w,height=h,color=c,fill_color=fill or c,fill_opacity=op,stroke_width=stroke).move_to(p(x,y))
def panel(x,y,w,h,c=T.surface,edge=EDGE,op=.46):
    return m.RoundedRectangle(width=w,height=h,corner_radius=.17,color=edge,stroke_width=1.6,fill_color=c,fill_opacity=op).move_to(p(x,y))
def dot(x,y,c=AQUA,r=.052): return m.Dot(p(x,y),color=c,radius=r)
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
def water(x,y,w=12,h=1.7):
    return m.VGroup(rect(x,y-h/2,w,h,"#163D62","#163D62",.77,0),seg((x-w/2,y),(x+w/2,y),"#6CBFFF",2.3))
def block(x,y,w=.82,h=.62):
    faces=m.VGroup(rect(0,0,w,h,"#CAE0EF","#567B95",1,2.0),
       poly([(-w/2,h/2),(-w*.29,h*.73),(w*.68,h*.73),(w/2,h/2)],"#C4DFED","#82A7BB",1.5),
       poly([(w/2,-h/2),(w*.68,-h*.23),(w*.68,h*.73),(w/2,h/2)],"#AED0E1","#3D5B76",1.5))
    return faces.shift(p(x,y))
def cargo(x,y,s=1,c="#DEA454"):
    g=m.VGroup(rect(0,0,.56,.30,"#D8EBF3",c,1,1.3))
    for i in range(1,5):
        xx=-.28+i*.112
        g.add(seg((xx,-.11),(xx,.11),"#574D49",.65))
    return g.scale(s).move_to(p(x,y))
def ship(x,y,s=1):
    # y is the deck datum, not the bounding-box centre.
    outer=[(-2.28,.10),(2.43,.10),(2.17,-.24),(1.62,-.65),(-1.78,-.65),(-2.12,-.36)]
    hull=poly(outer,"#D3EFF4","#4488A1",2.7)
    belly=poly([(-2.02,-.42),(1.92,-.42),(1.62,-.65),(-1.78,-.65)],"#D18E74","#A45B44",1.6)
    bridge=m.VGroup(rect(-1.44,.39,.64,.55,"#DAEBF0","#C4E6F2",1,1.5),
      rect(-1.48,.75,.73,.19,"#DAEBF0","#A8D6E8",1,1.5),
      rect(-1.47,.48,.44,.10,"#294857","#284D61",1,1),
      seg((-1.47,.85),(-1.47,1.04),MUTED,1.4))
    boxes=m.VGroup(*[cargo(i,.28,.96,c) for i,c in [(-.82,"#D87458"),(-.22,"#78B19D"),(.38,"#DCAD63"),(.98,"#5D9EBA"),(1.58,"#D87458")]])
    for i,c in [(-.23,"#B7A87B"),(.36,"#D3865D"),(.95,"#71ADBD")]: boxes.add(cargo(i,.58,.94,c))
    return m.VGroup(hull,belly,bridge,boxes).scale(s,about_point=p(0,0)).shift(p(x,y))
def shell(x,y,w=2.9,h=1.08):
    outer=[(-w/2,0),(-w*.36,-h),(w*.36,-h),(w/2,0)]
    inner=[(-w*.46,0),(-w*.325,-h*.89),(w*.325,-h*.89),(w*.46,0)]
    g=poly(outer+list(reversed(inner)),STEEL,"#90BDCB",2.5,1)
    return g.shift(p(x,y))
def displacement(x,y,wl,w=2.9,h=1.08):
    bot=y-h; half_b=w*.36
    hw=half_b+(wl-bot)/h*(w/2-half_b)
    o=poly([(x-hw,wl),(x+hw,wl),(x+half_b,bot),(x-half_b,bot)],GOLD,"#A97A4F",2,.45)
    for xx in np.linspace(x-half_b+.05,x+half_b-.30,9):
        o=m.VGroup(o,seg((xx,bot+.045),(xx+.26,wl-.035),GOLD,1.2))
    return o
def params():
    return json.loads(os.environ["VIDEO_PARAMETERS"])

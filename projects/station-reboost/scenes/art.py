"""EP05 的轨道、空间站和高度图。坐标以画面中心为原点。"""
import json
import os
import manimgx as m
from components.curves import parametric as curve, dashed_path as broken
from components.astronomy import shaded_earth as earth, station, rim_stars as stars
from components.drawing import p, arrow, plate, dash, disc, ring as circle
from components.classroom import THEME as theme, watermark
from components.lesson import Shot, shots

W, A, G, V, M = theme.ink, theme.primary, theme.accent, "#B6A4FF", theme.muted
L, B, SKIN, INK = "#597097", "#88C3FF", "#DBE8FE", theme.background
group = m.VGroup

def params():
    return json.loads(os.environ["VIDEO_PARAMETERS"])

def shot(scene, key):
    return Shot(scene, shots()[key])


def label(s,x,y,size=28,color=W,bold=False):
    return m.Text(s,font=theme.font,font_size=size,color=color,
                  weight=m.BOLD if bold else m.NORMAL).move_to(p(x,y))

def line(a,b,c=L,w=2):
    return m.Line(p(*a),p(*b),stroke_width=w,color=c)



def ring(x,y,r,c,w=3,op=1):
    return circle(x,y,r,c,w,op)

def dot(x,y,r,c):
    return disc(x,y,c,r)


def poly(vertices,c):
    return m.Polygon(*[p(x,y) for x,y in vertices],fill_color=c,fill_opacity=1,stroke_width=0)

def beacon(x,y,c=A):
    return group(ring(x,y,.14,c,4,.45),dot(x,y,.092,c),dot(x,y,.04,W))


def header(scene,title,tag):
    mode=label(tag,0,3.51,21,V)
    mode.shift((6.15-mode.get_right()[0])*m.RIGHT)
    scene.add(stars(),watermark(),mode,label(title,0,2.87,43,W,True),
              line((-6.13,2.42),(6.13,2.42),"#2C405F",1.6),
              line((-6.13,2.42),(-5.2,2.42),V,5))


def portrait():
    g=group(earth(-3.48,-.53,1.39))
    for r,c in [(1.63,"#365082"),(2.02,"#243958")]:
        g.add(ring(-3.48,-.53,r,c,2))
    return g

def axes(left,right,bottom=-1.34,top=1.48):
    return group(line((left,bottom),(left,top),M,2.6),line((left,bottom),(right,bottom),M,2.6),
                 poly([(right+.14,bottom),(right-.04,bottom+.067),(right-.04,bottom-.067)],M),
                 label("时间",right-.21,bottom-.35,24,M),
                 label("平均高度",left+.63,top+.36,25,M))

def delta():
    d=params()
    return f"{d['after_km']-d['before_km']:.1f} 公里"

"""本课的装订式生日卡、分数、标题和连线。"""
import json
import os
from math import prod
import manimgx as m
from components.classroom import THEME, watermark
from components.drawing import line, plate, p, disc, ring, poly
from components.lesson import Shot, shots
from components.quality import check_text

W, A, G, M = '#FFF8E8', '#64E6D4', '#F5D36A', '#BBCBE3'
PINK, NAVY, L = '#FF856F', '#0B1220', '#293C59'
group = m.VGroup

def data():
    return json.loads(os.environ['VIDEO_PARAMETERS'])

def shot(scene, key):
    return Shot(scene, shots()[key])

def label(s, x, y, size=30, c=W, width=12.1):
    t=m.Text(s,font=THEME.font,font_size=size,weight=m.BOLD,color=c)
    if t.width>width:
        t.scale(width/t.width)
    return t.move_to(p(x,y))

def header(scene, title, tag):
    title=label(title,0,2.93,42)
    marker=label(tag,0,3.51,20,G)
    marker.shift((6.12-marker.get_right()[0])*m.RIGHT)
    scene.add(watermark(),marker,title,line((-6.1,2.45),(6.1,2.45),L,1.5),
              line((-6.1,2.45),(-5.22,2.45),G,5))
    check_text(next(iter(shots().values())),100,title,'标题','title')

def card(value,x,y,scale=1,accent=A):
    parts=group(plate(.02,-.035,1.27,.99,'#637898',.115),
                plate(0,0,1.27,.99,W,.11),
                plate(0,.331,1.27,.328,accent,.105),
                plate(0,.213,1.27,.105,accent),
                label(value,0,-.154,27,NAVY,1.09))
    for u in (-.37,.37):
        parts.add(disc(u,.35,NAVY,.071),plate(u,.469,.075,.265,'#B5CBE3',.037))
    return parts.scale(scale).move_to(p(x,y))

def fraction(a,b,x,y,k=1):
    return group(label(str(a),x,y+.315*k,34*k,A),line((x-.55*k,y),(x+.55*k,y),W,2.6),
                 label(str(b),x,y-.315*k,34*k,W))

def replace(old,new):
    return m.Succession(m.FadeOut(old), m.FadeIn(new,shift=.08*m.UP))

def different(n,days):
    return prod((days-i)/days for i in range(n))

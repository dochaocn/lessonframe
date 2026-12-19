import math
import numpy as np
import manimgx as m
from components.classroom import THEME, watermark
from components.astronomy import rim_stars
from components.drawing import p,line,ring,dot,disc,panel,polyline,arrow,dash,bar,poly
from components.lesson import Shot,shots
W='#F6F1EB'; U='#B8C9E0'; A='#6BE1D5'; V='#C4B0FF'; G='#FFBD74'; E='#4E6785'; R='#FF8C64'
def txt(t,x,y,s=28,c=W,b=False,limit=None):
    ob=m.Text(t,font=THEME.font,font_size=s,color=c,weight=m.BOLD if b else m.NORMAL)
    if limit and ob.width>limit: ob.scale(limit/ob.width)
    return ob.move_to(p(x,y))
def head(s,t,tag):
    s.add(rim_stars(False,seed=73),watermark(),txt(t,0,2.86,43,W,True,12),txt(tag,5.00,3.49,18,V,limit=2.45),line((-6.13,2.39),(6.13,2.39),E,1.4),line((-6.13,2.39),(-5.03,2.39),A,3))
def card(x,y,w,h):
    return panel(x,y,w,h,fill='#162538',c=E,opacity=.76)
def badge(t,x,y,w,c=A,s=24):
    return m.VGroup(card(x,y,w,.56),txt(t,x,y,s,c,True,w-.19))
def shot(s):return Shot(s,shots()['explain'])
from components.planet_art import planet_surface
from components.optics import sun
from components.astronomy import shaded_earth
def cliff():
    gr=m.VGroup()
    a=[(-6.3,-1.06),(-5.2,-.64),(-4.1,-1.12),(-2.3,-.67),(-1.4,-1.2),(-.4,-1.35),(.9,-.63),(2,-1.02),(3.5,-.50),(4.49,-.72),(5.15,-.51),(6.3,-1.24)]
    b=[(-6.3,-1.62),(-4.5,-1.32),(-3.7,-1.65),(-1.8,-1.39),(-.7,-1.66),(.67,-1.64),(2,-1.18),(3.34,-1.46),(4.74,-1.16),(6.3,-1.45)]
    for points,color in [(a,'#203046'),(b,'#111D32')]:
        gr.add(poly([*points,(6.3,-2.11),(-6.3,-2.11)],color,color,1))
    for x,y,j in [(-4.85,1.23,1),(-2.04,.9,1.1),(.6,1.37,1.45),(3.88,1.10,1),(5.24,.70,.85)]:
        gr.add(dot(x,y,'#CBDCF0',.045*j),line((x-.11*j,y),(x+.11*j,y),'#7998C7',1),line((x,y-.1*j),(x,y+.1*j),'#7998C7',1))
    return gr

def state(t):
    a=math.tau*t/365.256
    b=math.tau*t/686.98
    e=np.array([math.cos(a),math.sin(a)])
    r=np.array([math.cos(b),math.sin(b)])*1.523679
    lon=math.degrees(math.atan2(*(r-e)[::-1]))
    return e,r,lon

def pos(c,u,a):
    return tuple(np.asarray(c)+u*a)

def sky(t):
    return (5.05*t/115, .2+state(t)[2]/20*1.43)

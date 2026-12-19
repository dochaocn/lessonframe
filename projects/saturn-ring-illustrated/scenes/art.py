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
from geometry import hemispheres,world
from components.planet_art import planet_surface
from components.astronomy import shaded_earth

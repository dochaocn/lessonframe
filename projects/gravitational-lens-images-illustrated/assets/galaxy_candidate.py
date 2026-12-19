"""Illustrative two-arm spiral galaxy with angular projection."""
import math
import manimgx as m
import numpy as np
from components.drawing import p, disc

def _ellipse(x,y,w,h,c,op=1,stroke=0):
    return m.Ellipse(width=w,height=h,fill_color=c,fill_opacity=op,stroke_color=c,stroke_width=stroke).move_to(p(x,y))

def spiral_galaxy(x,y,r,*,inclination=.62,rotation=-.25,color='#86BFFF',seed=11):
    """An illustrative two-arm galaxy, not a measured target. Radius r; inclination is projected axial ratio."""
    q=inclination; cs,sn=math.cos(rotation),math.sin(rotation)
    def xy(a,b): return x+a*cs-b*sn,y+a*sn+b*cs
    rng=np.random.default_rng(seed)
    g=m.VGroup()
    for f in (1,.8,.59,.40):
        g.add(_ellipse(x,y,2*r*f,2*q*r*f,color,.07).rotate(rotation))
    for arm in range(2):
        for i,t in enumerate(np.linspace(.24,5.0,39)):
            rr=r*(.1+.165*t); theta=t+arm*math.pi
            a,b=xy(rr*math.cos(theta),q*rr*math.sin(theta))
            g.add(_ellipse(a,b,r*(.108-.009*t),r*(.075-.008*t), color,.55).rotate(theta+rotation))
            if i%3==0: g.add(disc(a+r*rng.uniform(-.06,.06),b+r*rng.uniform(-.06,.06),'#E4F8FF',r*.009))
    g.add(_ellipse(x,y,r*.53,r*.32,'#FFD8AA',.47).rotate(rotation),_ellipse(x,y,r*.36,r*.21,'#FFEAC9',.78).rotate(rotation),disc(x,y,'#FFF4DC',r*.075))
    return g

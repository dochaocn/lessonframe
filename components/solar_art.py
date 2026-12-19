"""立体插画太阳：光球粒化、边缘变暗和示意剖面。"""
from functools import lru_cache
import numpy as np
import manimgx as m
from components.drawing import p

def _field(x, y, count, seed):
    # Smooth deterministic coarse grid sampled with independent values, no repeated stripes.
    table = np.random.default_rng(seed).random((count+2,count+2), dtype=np.float32)
    u = np.clip((x+1.31)/2.62*count,0,count)
    v = np.clip((y+1.31)/2.62*count,0,count)
    i,j=u.astype(int),v.astype(int)
    a,b=u-i,v-j
    a,b=a*a*(3-2*a),b*b*(3-2*b)
    return (1-b)*((1-a)*table[j,i]+a*table[j,i+1])+b*((1-a)*table[j+1,i]+a*table[j+1,i+1])

@lru_cache(maxsize=12)
def _bitmap(n,spot,section):
 a=(np.arange(n,dtype=np.float32)+.5)/n*2.62-1.31
 x,y=np.meshgrid(a,-a); rr=np.hypot(x,y); z=np.sqrt(np.maximum(1-rr**2,0))
 dx=(_field(x,y,16,19)-.5)*.14;dy=(_field(x,y,17,21)-.5)*.14
 grains=_field(x+dx,y+dy,68,31)
 mesh=np.clip(.24+.60*grains**.65+.20*_field(x,y,134,7),0,1); bright=np.clip(.37+.48*z-.18*x+.11*y+.25*mesh,0,1)
 red=np.clip(200+60*bright,0,255); green=64+166*bright; blue=19+111*bright+34*mesh
 if spot:
  for sx,sy,r in [(.22,.16,.227),(-.39,-.35,.105)]:
   u,v=x-sx,(y-sy)*1.16; angle=np.arctan2(v,u); d=np.hypot(u,v)/(r*(1+.11*np.sin(angle*3)+.057*np.cos(angle*8)))
   p=np.clip((1.02-d)*7,0,1)*.50
   dark=np.clip((.71-d)*12,0,1)*.79
   fil=.08*np.sin(angle*45+d*4)*np.clip(1.1-d,0,1)
   power=np.clip((1-p)*(1-dark)+fil,0,1)
   red*=power; green*=power; blue=blue*power+(1-power)*9
 if section:
  w=np.clip((x+.02)*n/3,0,1)
  cut=(.13+.77*np.maximum(0,1-rr)**.47)
  cut+=.06*np.sin(rr*36)*np.exp(-rr*.55)+.05*mesh
  for rad in [.25,.71,.95]: cut+=.25*np.exp(-((rr-rad)/.012)**2)
  red=red*(1-w)+np.clip(178+96*cut,0,255)*w
  green=green*(1-w)+(48+204*cut)*w
  blue=blue*(1-w)+(46+145*cut)*w
 alpha=np.clip((1-rr)*n/2.62+.5,0,1)
 halo=np.exp(-np.maximum(rr-1,0)*17)*np.clip((1.31-rr)*10,0,1)*.32
 red=np.where(rr>1,226,red); green=np.where(rr>1,90,green);blue=np.where(rr>1,43,blue)
 return np.clip(np.dstack((red,green,blue,255*np.maximum(alpha,halo))),0,255).astype(np.uint8)
def photosphere(x,y,r,*,spot=False,section=False,n=480):
 ob=m.ImageMobject(_bitmap(n,spot,section).copy());ob.width=2.62*r
 return ob.move_to(p(x,y))

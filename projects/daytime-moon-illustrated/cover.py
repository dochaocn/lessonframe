import math
import manimgx as m
from components.cover import CourseCover
from components.lunar_art import lunar_globe
from components.orbital_art import relief_earth
from components.drawing import p,disc,ring,line,poly
from components.astronomy import rim_stars
from styles.art import material_fill
class StoryCover(CourseCover):
 def draw_cover(self,project,w,h):
  self.add(rim_stars(True,seed=527))
  wide=w>h; u=min(w,h)
  y=-.175*h if wide else -.171*h
  x=.15*w if wide else 0.; r=.235*u if wide else .255*u
  haze=m.Ellipse(width=2.95*r,height=1.18*r,stroke_width=0,fill_color='#142944',fill_opacity=.55).rotate(.22).move_to(p(x,y-.78*r))
  self.add(haze)
  pane=m.Ellipse(width=3.13*r,height=2.04*r,stroke_width=0).move_to(p(x,y))
  material_fill(pane,'#467CA5',shades=['#2A4A77','#4E8FB6','#A5CFDA'],direction=(0,-1,0))
  self.add(pane,disc(x-.91*r,y+.29*r,'#FFDA95',.23*r),lunar_globe(x+.44*r,y-.01*r,.62*r,.44,math.pi,tint='#DDE8EC',shadow='#6698AF',n=450))
  self.add_title(project['title'],w,h)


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
  self.add(rim_stars(True,seed=526))
  wide=w>h; u=min(w,h)
  y=-.175*h if wide else -.171*h
  x=.15*w if wide else 0.; r=.235*u if wide else .255*u
  haze=m.Ellipse(width=2.95*r,height=1.18*r,stroke_width=0,fill_color='#142944',fill_opacity=.55).rotate(.22).move_to(p(x,y-.78*r))
  self.add(haze)
  self.add(lunar_globe(x-.88*r,y+.14*r,.67*r,.22,.21,n=400),lunar_globe(x+.78*r,y-.02*r,.99*r,.96,-.20,n=475))
  self.add_title(project['title'],w,h)


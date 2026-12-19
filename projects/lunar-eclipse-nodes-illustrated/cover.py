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
  self.add(rim_stars(True,seed=528))
  wide=w>h; u=min(w,h)
  y=-.175*h if wide else -.171*h
  x=.15*w if wide else 0.; r=.235*u if wide else .255*u
  haze=m.Ellipse(width=2.95*r,height=1.18*r,stroke_width=0,fill_color='#142944',fill_opacity=.55).rotate(.22).move_to(p(x,y-.78*r))
  self.add(haze)
  ex=x-.70*r
  p0=relief_earth(520);p0.width=1.58*r;p0.move_to(p(ex,y))
  self.add(poly([(ex,y+.57*r),(x+1.7*r,y+.27*r),(x+1.7*r,y-.27*r),(ex,y-.57*r)],'#536489','#223756',0,.82),p0,
  line((x-1.52*r,y-.49*r),(x+1.76*r,y+1.04*r),'#B4A4E4',3),lunar_globe(x+1.06*r,y+.66*r,.49*r,.92,math.pi,n=405))
  self.add_title(project['title'],w,h)


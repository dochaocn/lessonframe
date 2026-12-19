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
  self.add(rim_stars(True,seed=529))
  wide=w>h; u=min(w,h)
  y=-.175*h if wide else -.171*h
  x=.15*w if wide else 0.; r=.235*u if wide else .255*u
  haze=m.Ellipse(width=2.95*r,height=1.18*r,stroke_width=0,fill_color='#142944',fill_opacity=.55).rotate(.22).move_to(p(x,y-.78*r))
  self.add(haze)
  q=disc(x,y,'#FFC176',r)
  material_fill(q,'#FFC176',shades=['#FF8F47','#FFB362','#FFE7A1'],direction=(-.63,1,0))
  self.add(ring(x,y,1.14*r,'#DA7644',12,.26),ring(x,y,1.08*r,'#E6A45A',8,.46),q,lunar_globe(x,y,r*.813,0,0.,shadow='#222940',n=488))
  self.add_title(project['title'],w,h)


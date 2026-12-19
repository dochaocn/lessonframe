from components.cover import CourseCover
from components.astronomy import rim_stars
from scenes.art import planet
class Cover(CourseCover):
 def draw_cover(self,project,w,h):
  wide=w>h;k=min(w,h)
  x,y,r=(.199*w,-.174*h,.239*k) if wide else (.107*w,-.157*h,.289*k)
  a,b,c=(-.186*w,-.287*h,.14*k) if wide else (-.229*w,-.257*h,.15*k)
  self.add(rim_stars(True,seed=708),planet(a,b,c,False,550),planet(x,y,r,True,750))
  self.add_title(project['title'],w,h,split_after='远，')

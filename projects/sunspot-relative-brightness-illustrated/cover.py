from components.cover import CourseCover
from components.astronomy import rim_stars
from scenes.art import sphere,orbit
class Cover(CourseCover):
 def draw_cover(self,project,w,h):
  wide=w>h; k=min(w,h); x,y=(.19*w,-.17*h) if wide else (.052*w,-.18*h); r=(.27 if wide else .301)*k
  self.add(rim_stars(True,seed=128),sphere(x,y,r,spot=True,section=False,n=700))
  self.add_title(project['title'],w,h,split_after='黑子')

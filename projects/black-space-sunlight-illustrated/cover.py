from components.cover import CourseCover
from scenes.art import *
class Cover(CourseCover):
    def draw_cover(self,project,w,h):
        u=min(w,h);wide=w>h
        self.add(rim_stars(True,seed=691))
        x,y=(.19*w,-.16*h) if wide else (.10*w,-.254*h)
        sx,sy=(-.29*w,.065*h) if wide else (-.24*w,-.035*h)
        self.add(world(x,y,.222*u),ball(sx,sy,.083*u))
        for k in (-.028,0,.028): self.add(gline((sx+.098*u,sy+k*u),(x-.179*u,y+.124*u+k*u),G))
        self.add_title(project["title"],w,h,split_after="太空")

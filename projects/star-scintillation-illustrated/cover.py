from components.cover import CourseCover
from scenes.art import *
class Cover(CourseCover):
    def draw_cover(self,project,w,h):
        u=min(w,h);wide=w>h
        self.add(rim_stars(True,seed=254))
        x,y=(.247*w,-.205*h) if wide else (.092*w,-.245*h)
        sx,sy=(.252*w,.107*h) if wide else (-.18*w,.062*h)
        tx,ty=(-.216*w,-.292*h) if wide else (-.24*w,-.31*h)
        a=math.atan2(sy-ty,sx-tx)-math.pi;s=.152*u
        self.add(shell(x,y,.228*u),ball(sx,sy,.035*u),scope(tx,ty,s,a),dash((sx,sy),(tx-.94*s*math.cos(a),ty-.94*s*math.sin(a)),G,2.2,length=.13))
        self.add_title(project["title"],w,h,split_after="星星")

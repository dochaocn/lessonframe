from components.cover import CourseCover
from scenes.art import *
class Cover(CourseCover):
    def draw_cover(self,project,w,h):
        u=min(w,h);wide=w>h
        self.add(rim_stars(True,seed=334))
        cx,cy=(.035*w,-.195*h) if wide else (-.116*w,-.21*h)
        sx,sy=(-.307*w,-.29*h) if wide else (-.259*w,-.352*h)
        a=math.atan2(cy-sy,cx-sx)
        self.add(ball(sx,sy,.090*u),comet(cx,cy,a,.112*u),ball(cx,cy,.057*u,["#EFF5E5","#91BDCF","#2E4569"],"rock"))
        self.add_title(project["title"],w,h,split_after="尾巴")

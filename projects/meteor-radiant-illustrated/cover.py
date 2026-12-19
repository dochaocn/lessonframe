from components.cover import CourseCover
from scenes.art import *
class Cover(CourseCover):
    def draw_cover(self,project,w,h):
        u=min(w,h);wide=w>h
        self.add(rim_stars(True,seed=151))
        x,y=(.135*w,-.14*h) if wide else (.023*w,-.125*h)
        self.add(trails(x,y,.435*u),trails(x,y,.435*u,True),ring(x,y,.026*u,C,2.4),world(-.26*w if wide else -.16*w,-.369*h if wide else -.335*h,.115*u))
        self.add_title(project["title"],w,h,split_after="流星雨")

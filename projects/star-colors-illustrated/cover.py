from components.cover import CourseCover
from scenes.art import *
class Cover(CourseCover):
    def draw_cover(self,project,w,h):
        u=min(w,h);wide=w>h
        self.add(rim_stars(True,seed=612))
        y=-.203*h if wide else -.25*h
        ax,bx=(-.215*w,.192*w) if wide else (-.226*w,.20*w)
        self.add(ball(ax,y,.125*u,RED),ball(bx,y+.027*h,.163*u,BLUE),band(.02*w,-.438*h,.68*w,.024*u))
        self.add_title(project["title"],w,h,split_after="恒星")

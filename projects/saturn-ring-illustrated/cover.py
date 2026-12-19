import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'scenes'))
from geometry import world
from components.cover import CourseCover
from components.astronomy import rim_stars
class TopicCover(CourseCover):
    def draw_cover(self,project,w,h):
        self.add(rim_stars(True,seed=20))
        wide=w>h
        x,y=(.161*w,-.14*h) if wide else (0,-.218*h)
        r=min(w,h)*(.142 if wide else .181)
        self.add(*world(x,y,r,26,-.215))
        self.add_title(project['title'],w,h,split_after='土星环')

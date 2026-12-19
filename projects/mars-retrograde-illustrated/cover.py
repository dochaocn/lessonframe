import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'scenes'))
from components.planet_art import planet_surface
import manimgx as m
from components.cover import CourseCover
from components.astronomy import rim_stars
from components.drawing import polyline, dot
class TopicCover(CourseCover):
    def draw_cover(self,project,w,h):
        self.add(rim_stars(True,seed=19))
        wide=w>h
        x,y=(.203*w,-.16*h) if wide else (.11*w,-.205*h)
        r=min(w,h)*(.165 if wide else .196)
        u=min(w,h)
        def pos(a,b):return (u*a,u*b)
        pts=[pos(a,b) for a,b in [(-.48 if wide else -.40,-.28),(-.32,-.20),(-.20,-.12),(-.26,-.049),(-.13,-.025),(.03,-.065),(.13,-.122)]]
        self.add(polyline(pts,'#69799D',3),*[dot(*xy,'#C5ABE8',.024*u) for xy in pts[::2]],planet_surface(x,y,r))
        self.add_title(project['title'],w,h,split_after='有时')

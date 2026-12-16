import manimgx as m
from components.cover import CourseCover, heading
from scenes.art import p, astronaut, stars, earth, ball, ring, A, V, G, dot, group

class WeightlessCover(CourseCover):
    def draw_cover(self,project,w,h):
        self.add(stars(True))
        for r,c,wid in [(3.28,"#23395F",20),(3.18,"#417BC2",12),(3.11,A,6)]:
            self.add(ring(6.3,-4.24,r,c,wid))
        self.add(earth(6.3,-4.24,3.02))
        body,arm,pivot=astronaut()
        arm.rotate(.02,about_point=pivot)
        actor=group(body,arm).rotate(-.32,about_point=m.ORIGIN).scale(1.86,about_point=m.ORIGIN).shift(p(2.61,.12))
        self.add(actor,ball(5.45,.98,.48))
        for x,y in [(1.22,2.38),(5.93,2.68),(1.25,-2.45),(4.83,2.12)]:
            self.add(dot(x,y,V,.048),ring(x,y,.123,V,1.9))
        title=project["title"].replace("为什么","为什么\n").replace("里的","里的\n")
        words=heading(title,6.66,5.24,{"空间站里的":V,"失重？":G})
        self.add(words.shift((-6.06-words.get_left()[0])*m.RIGHT))

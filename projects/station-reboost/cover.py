import manimgx as m
from components.cover import CourseCover, heading
from scenes.art import stars, earth, station, ring, dot, p, curve, V, G, A, B

class ReboostCover(CourseCover):
    def draw_cover(self,project,w,h):
        self.add(stars(True))
        for r,c,sw in [(4.87,"#1C3155",5),(4.29,"#314E79",5),(3.61,"#4873A5",6),(3.23,A,9)]:
            self.add(ring(5.94,-3.68,r,c,sw))
        self.add(earth(5.94,-3.68,3.08))
        self.add(curve(lambda t:(.45+7.2*t,-4.4+15.3*t-7.28*t*t),A,6))
        self.add(station(3.68,1.02,.94,.4))
        for x,y in [(1.34,2.78),(5.98,2.8),(2.18,-2.41)]:
            self.add(dot(x,y,.056,G),ring(x,y,.128,G,2))
        s=project["title"].replace("为什么","为什么\n").replace("需要","需要\n")
        words=heading(s,6.69,5.05,{"空间站需要":V,"定期抬高轨道？":G})
        self.add(words.shift((-6.1-words.get_left()[0])*m.RIGHT))

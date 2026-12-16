import math
import manimgx as m
import numpy as np
from components.lesson import Shot, shots
from art import header, inside, group, station, earth, arrow, txt, ring, p, A, G, V, M, params

class Orbit(m.Scene):
    def construct(self):
        header(self,"从地球看，空间站在怎样运动？","时间压缩 · 非等比")
        s=Shot(self,shots()["orbit"])
        room,actor,arm,orb,_=inside(True)
        cabin=group(room,actor,arm,orb)
        self.add(cabin)
        x,y,r=-3.05,.10,1.84
        ship=station(x,y+r)
        globe=group(earth(x,y,1.12),ring(x,y,r,A,2,.32),ship)
        s.play("out",m.Transform(cabin,cabin.copy().scale(.52).move_to(p(3.06,.21))))
        s.play("world",m.FadeIn(globe),m.FadeIn(txt("舱内放大",3.06,1.72,27,V)))
        grav=arrow((x,y+r-.28),(x,y+.61),G)
        s.play("vector",m.FadeIn(grav),m.FadeIn(txt("地球引力",-5.23,1.74,24,G,True)))
        angle=math.radians(params()["arc_degrees"])
        path=m.VMobject(color=A,stroke_width=4)
        path.set_points_as_corners([p(x+r*math.sin(t),y+r*math.cos(t)) for t in np.linspace(0,angle,180)])
        s.play("turn",m.Rotate(group(ship,grav),angle=-angle,about_point=p(x,y),rate_func=m.linear),
               m.Create(path,rate_func=m.linear))
        s.play("name",m.FadeIn(txt("一起自由下落",3.06,-1.39,36,A,True)))
        s.finish()

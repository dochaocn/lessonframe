import math
import manimgx as m
from components.lesson import Shot, shots
from visuals import ui, p, earth, sat, ring, txt, circle_arc, FLOW, GRAV, MUTED

class SatelliteOpening(m.Scene):
    def construct(self):
        ui(self,1,"为什么卫星一直在坠落，却掉不下来？")
        s=Shot(self,shots()["hook"])
        x,y,r,R=-2.86,.07,1.88,1.29
        g=earth(x,y,R); obj=sat(x,y+r,.65)
        s.play("enter",m.FadeIn(m.VGroup(g,obj,ring(x,y,r,FLOW,2,.33))),m.FadeIn(txt("地球剖面 · 示意",3.15,1.09,28,MUTED)))
        path=circle_arc(x,y,r,math.tau*.81)
        flux=txt("绕行的卫星",3.12,.42,42,FLOW)
        s.play("circle",m.Create(path,rate_func=m.linear),
               m.Rotate(obj,angle=-math.tau*.81,about_point=p(x,y),rate_func=m.linear),m.FadeIn(flux))
        s.play("question",m.FadeIn(txt("它在落，但没落地。",3.10,-.57,37,GRAV)),
               m.FadeIn(txt("运动方向与引力方向各是什么？",3.10,-1.24,26,MUTED)))
        s.finish()

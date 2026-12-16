import math
import manimgx as m
from components.lesson import Shot, shots
from visuals import ui, p, earth, sat, vec, line, txt, circle_arc, FLOW, GRAV, MUTED

class WhyThePathCurves(m.Scene):
    def construct(self):
        ui(self,2,"卫星想直飞，引力让它转向")
        s=Shot(self,shots()["vectors"])
        x,y,r=-3.36,-.18,1.59
        A=(x,y+r)
        v=vec((x+.29,y+r),(x+1.10,y+r),FLOW)
        a=vec((x,y+r-.20),(x,y+r-.97),GRAV)
        ship=sat(*A,.62)
        s.play("origin",m.FadeIn(m.VGroup(earth(x,y,1.16),ship,v)),
               m.FadeIn(txt("同一起点、同一初速度",3.77,1.65,27,MUTED)))
        tangent=m.DashedLine(p(*A),p(1.4,A[1]),color=MUTED,stroke_width=2.4)
        s.play("straight",m.Create(tangent),m.FadeIn(txt("无引力：沿切线直飞",3.77,.89,31,MUTED)))
        s.play("gravity",m.FadeIn(a),m.FadeIn(txt("有引力：始终朝向地心",3.77,.22,32,GRAV)))
        group=m.VGroup(v,a,ship)
        phi=math.radians(131)
        arc=circle_arc(x,y,r,phi)
        s.play("bend",m.Rotate(group,angle=-phi,about_point=p(x,y),rate_func=m.linear),
               m.Create(arc,rate_func=m.linear))
        s.play("labels",m.FadeIn(txt("青：切向速度",3.77,-.59,30,FLOW)),
               m.FadeIn(txt("金：朝向地心的引力",3.77,-1.19,30,GRAV)))
        s.finish()

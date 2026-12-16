import math
import manimgx as m
from components.lesson import Shot,shots
from visuals import p,ui,txt,sun,eye,dot,arc,arrow,line,params,RED,VIOLET,SUN,AQUA,MUTED

class WhatFortyTwoDegreesMeans(m.Scene):
    def construct(self):
        ui(self,3,"42° 要从眼睛量，不是从水滴量")
        s=Shot(self,shots()["angle"])
        ax,ay=-2.91,.22
        d=params()
        raylen=2.77
        s.play("axis",m.FadeIn(m.VGroup(sun(-5.55,.22,.31),eye(ax,ay,.41),
           arrow((-4.99,.22),(-3.70,.22),SUN),arrow((ax+.16,ay),(ax+4.53,ay),MUTED),
           txt("太阳在后",-5.46,-.53,25,SUN),txt("背太阳方向",-.02,.54,25,MUTED))))
        for id,deg,c,sg,yy,lab in [("red",d["red_deg"],RED,1,1.42,"红｜外圈"),("violet",d["violet_deg"],VIOLET,-1,-.89,"紫｜内圈")]:
            angle=math.radians(deg)*sg
            x,y=ax+math.cos(angle)*raylen,ay+math.sin(angle)*raylen
            g=m.VGroup(line((ax,ay),(x,y),c,3.5),dot(x,y,c,.089),arc(ax,ay,.68,0,angle,c,2.4),
                       txt(f"{deg}°",ax+.97,ay+sg*.34,25,c),
                       txt(f"{lab}：约 {deg}°",3.97,yy,32,c))
            s.play(id,m.FadeIn(g))
        s.play("key",m.FadeIn(txt("线条表示向外看的方向，光沿相反方向来到眼睛。",2.25,-1.77,23,MUTED)))
        s.finish()

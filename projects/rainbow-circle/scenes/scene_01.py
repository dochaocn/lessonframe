import manimgx as m
from components.lesson import Shot,shots
from visuals import ui,txt,sky,ground,rainbow,sun,eye,dot,arrow,AQUA,SUN,MUTED

class APartOfACircle(m.Scene):
    def construct(self):
        ui(self,1,"为什么彩虹其实是一个圆？")
        s=Shot(self,shots()["window"])
        x=-2.8
        scene=m.VGroup(sky(x,.03,6.29,4.03),ground(x,-.70,6.13,1.22),
           txt("地平线",x,-1.26,24,MUTED))
        s.play("sky",m.FadeIn(scene))
        s.play("arc",m.Create(rainbow(x,-.91,2.27,-.70,gap=.051,width=5.5)))
        setup=m.VGroup(sun(.83,.77,.31),eye(2.57,.77),arrow((1.32,.77),(2.06,.77),SUN),
          arrow((2.93,.77),(3.42,.77),AQUA),txt("太阳在身后",1.12,.05,25,SUN),
          txt("面对受光的水滴",3.68,-.23,27,AQUA),
          *[dot(3.67+i*.44,.63+(i%2)*.31,AQUA,.07) for i in range(4)],
          txt("下半圈，去哪儿了？",3.31,-1.52,31))
        s.play("where",m.FadeIn(setup))
        s.finish()

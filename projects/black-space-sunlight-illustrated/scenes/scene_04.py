from art import *
from components.lunar_art import lunar_globe
class Part(m.Scene):
    def construct(self):
        hdr(self,"背景暗，物体照样可以亮","同一眼睛 · 光的反射示意")
        self.add(source(last=2.74),eye(0,-1.42));s=q(self)
        s.play("a1",m.FadeIn(lunar_globe(3.49,.53,.72,.53,math.pi,n=236)))
        s.play("a2",m.FadeIn(GROUP(gline((3.24,-.08),(.23,-1.31),C),tip((3.24,-.08),(.23,-1.31),C),txt("反射光",1.89,-.95,23,C,True))))
        s.play("a3",m.FadeIn(txt("月面能亮，附近背景仍暗",-2.72,-1.74,25,G,True,4.9)))
        s.finish()

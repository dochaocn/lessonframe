from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"为什么彗星的尾巴不总是拖在身后？","日心俯视 · 非实际比例")
        self.add(ball(-4.62,-.18,.82),comet(-1.31,.26,.12,1.17,False),txt("太阳",-4.62,-1.34,26,G))
        s=q(self)
        s.play("a1",m.FadeIn(GROUP(tip((-1.48,.37),(-.04,1.63),V),txt("运动方向",.07,1.90,23,V,True))))
        s.play("a2",m.FadeIn(GROUP(dash((-3.72,.07),(-1.67,.21),G,2),card("判断青色尾巴","先找太阳",3.16,-1.56,C))))
        s.finish()

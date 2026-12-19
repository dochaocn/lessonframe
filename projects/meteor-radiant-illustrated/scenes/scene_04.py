from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"回推来向，辨认同一股流星","辐射点不等于发射点")
        x,y=-1.91,.16; self.add(trails(x,y,4.30));s=q(self)
        s.play("a1",m.FadeIn(GROUP(trails(x,y,4.30,True),ring(x,y,.14,C,2.6),txt("同群来向",-2.24,-.48,24,C,True))))
        s.play("a2",m.FadeIn(GROUP(tip((4.93,.78),(3.33,.51),O),dash((4.94,.78),(5.77,.93),O,2),txt("不同来向",3.72,1.42,24,O,True))))
        s.play("a3",m.FadeIn(card("天空中的方向","不是从一点炸开",3.51,-1.49,G,5.05)))
        s.finish()

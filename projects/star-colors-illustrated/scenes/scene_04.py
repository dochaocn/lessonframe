from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"恒星本色可以提示表面温度","从偏红到偏蓝白 · 温度上升")
        for x,co,n in [(-3.83,RED,"偏红"),(0,CREAM,"偏暖白"),(3.83,BLUE,"偏蓝白")]: self.add(ball(x,.51,.73,co),txt(n,x,-.63,26,co[1],True))
        s=q(self)
        s.play("a1",m.FadeIn(GROUP(tip((-4.10,-1.41),(4.10,-1.41),V),txt("表面温度升高",0,-1.78,24,V,True))))
        s.play("a2",m.FadeIn(txt("精确测量仍需要分析完整光谱",.05,1.82,25,W,True)))
        s.finish()

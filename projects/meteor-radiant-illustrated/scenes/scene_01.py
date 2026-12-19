from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"为什么流星雨看起来从同一个点飞出来？","实际发光与回推线 · 不同颜色")
        x,y=.10,.15; t=trails(x,y,5.52);s=q(self)
        # Show a real streak while the opening question is read; reveal the remaining streaks in sequence.
        self.add(t[0])
        s.play("a1",m.LaggedStart(*(m.FadeIn(o) for o in list(t)[1:]),lag_ratio=.13))
        s.play("a2",m.FadeIn(GROUP(trails(x,y,5.52,True),ring(x,y,.15,C,2.6),txt("辐射点",.32,-.53,26,C,True))))
        s.finish()

from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"为什么星星看起来会眨眼？","立体观测示意 · 恒星短时稳定")
        self.add(shell(-3.99,-.50,1.29),ball(-1.25,1.11,.25),scope(3.64,.03,1.02,-.26));s=q(self)
        s.play("a1",m.FadeIn(GROUP(gline((-.87,.99),(2.69,.30)),txt("恒星：保持稳定",.035,1.44,23,G,True))))
        a,ra=meter(3.37,-1.49,4.12);self.add(a)
        s.play("a2",ra(swing));s.finish()

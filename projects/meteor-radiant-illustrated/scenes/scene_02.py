from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"侧面看：不是从同一点发射","地心参照 · 流星体近乎平行")
        self.add(world(4.32,-.67,1.02),lanes(-1.28,.18,7.4))
        bg=GROUP()
        for k in (-.73,-.23,.29,.75): bg.add(ball(-4.56,.38+k,.075,["#FFFBE0","#F5BA76","#69374C"]),gline((-5.02,.405+k),(-4.65,.392+k),G))
        self.add(bg);s=q(self)
        s.play("a1",bg.animate.shift(p(5.42,-.33)))
        s.play("a2",m.FadeIn(card("侧面参照","方向近似，路径分开",-1.09,-1.62,C,5.5)))
        s.finish()

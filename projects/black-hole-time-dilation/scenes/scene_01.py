import manimgx as m
from components.lesson import Shot, shots
from visuals import base, hole, clock, txt, FAR, NEAR, MUTED

class BlackHoleTimeQuestion(m.Scene):
    def construct(self):
        base(self,1,"为什么黑洞附近的时间会变慢？")
        s=Shot(self,shots()["setup"])
        obj=hole(-3.55,.25,1.0)
        s.play("hole",m.FadeIn(obj),m.FadeIn(txt("黑洞 · 教学示意",-3.55,-1.46,25,MUTED)))
        far,fh=clock(.45,.35,FAR,.68)
        near,nh=clock(3.85,.35,NEAR,.68)
        s.play("clocks",m.FadeIn(m.VGroup(far,fh,txt("远方的钟",.45,1.50,30,FAR))),
               m.FadeIn(m.VGroup(near,nh,txt("黑洞外的悬停钟",3.85,1.50,30,NEAR))))
        self.add(txt("两只钟相同，只改变它们的位置",2.26,-.78,28,MUTED))
        s.play("prompt",m.FadeIn(txt("如果一起开始，结果一样吗？",2.25,-1.52,31)))
        s.finish()

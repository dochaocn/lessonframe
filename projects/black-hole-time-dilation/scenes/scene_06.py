import manimgx as m
from components.lesson import Shot, shots, hold_question
from visuals import base, txt, box, params, rate, NEAR, MUTED

class CheckUnderstanding(m.Scene):
    def construct(self):
        base(self,6,"想一想：把黑洞附近的钟移远")
        t=shots()
        s=Shot(self,t["ask"])
        xvals=[-4.16,0,4.16]
        opts=m.VGroup(*[m.VGroup(box(x,.06,3.50,.94),txt(title,x,.06,33))
                        for title,x in zip(["少于 6 秒","等于 6 秒","多于 6 秒"],xvals)])
        setup=m.VGroup(txt("把近钟从 4/3 个视界半径，移到 2 个视界半径。",0,1.68,31),
                      txt("同样等远方 12 秒，它比原来的 6 秒多还是少？",0,1.08,29,MUTED))
        s.play("question",m.FadeIn(setup),m.FadeIn(opts))
        s.finish()
        hold_question(self,t["think"])
        s=Shot(self,t["answer"])
        factor=rate(params()["near_r_change"][1])
        answer=txt(f"约 {12*factor:.1f} 秒    ︱    更接近远方钟的速率",0,-1.37,31,NEAR)
        s.play("reveal",m.FadeIn(answer),m.FadeIn(m.VGroup(box(4.16,.06,3.50,.94,stroke=NEAR,opacity=1),txt("多于 6 秒",4.16,.06,33,NEAR))))
        s.finish()

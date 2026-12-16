import manimgx as m
from components.lesson import Shot, shots, hold_question
from visuals import ui, earth, sat, box, txt, vec, p, FLOW, GRAV, MUTED

class CheckWhatKeepsItInOrbit(m.Scene):
    def construct(self):
        ui(self,6,"想一想：如果横向速度突然变成零？")
        t=shots()
        s=Shot(self,t["ask"])
        xs=[-4.04,0,4.04]
        opts=m.VGroup(*[m.VGroup(box(x,.00,3.52,.89),txt(word,x,0,30))
            for word,x in zip(["保持原轨道","朝地心落下","飞离地球"],xs)])
        q=m.VGroup(txt("不是关发动机，而是把原有横向速度瞬间变成零。",0,1.59,31),
                   txt("其余不变，只受地球引力。会发生什么？",0,.96,29,MUTED))
        s.play("question",m.FadeIn(q),m.FadeIn(opts))
        s.finish()
        hold_question(self,t["think"])
        s=Shot(self,t["answer"])
        good=m.VGroup(box(0,0,3.52,.89,s=GRAV,opacity=1),txt("朝地心落下",0,0,30,GRAV))
        obj=sat(3.54,-.96,.45)
        self.add(obj,earth(5.42,-1.30,.55))
        s.play("reveal",m.FadeIn(good),
               m.FadeIn(txt("绕行需要横向速度，引力负责转弯。",-1.20,-1.44,29,FLOW)),
               obj.animate(rate_func=m.linear).move_to(p(4.86,-1.20)))
        s.finish()

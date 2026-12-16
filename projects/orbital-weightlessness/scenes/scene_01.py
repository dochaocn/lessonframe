import manimgx as m
from components.lesson import Shot, shots
from art import header, inside, bracket, txt, group, FLOOR, G, A

class Release(m.Scene):
    def construct(self):
        header(self,"为什么空间站里的宇航员会失重？","舱内视角 · 示意")
        s=Shot(self,shots()["release"])
        room,actor,arm,orb,pivot=inside()
        self.add(room,actor,arm,orb)
        s.play("let_go",m.Rotate(arm,angle=-.95,about_point=pivot))
        gap=group(bracket(0,FLOOR,.405),txt("舱底",.62,-1.28,27,A))
        s.play("gap",m.FadeIn(gap))
        note=txt("间距几乎不变",1.71,-.18,31,G)
        s.play("mark",m.FadeIn(note))
        s.play("focus",m.FadeOut(gap),m.FadeOut(note))
        s.finish()

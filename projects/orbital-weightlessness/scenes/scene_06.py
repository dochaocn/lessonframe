import manimgx as m
from components.lesson import Shot, shots
from art import header, inside, bracket, txt, group, FLOOR, G, A, V

class Return(m.Scene):
    def construct(self):
        header(self,"为什么空间站里的宇航员会失重？","舱内视角 · 示意")
        s=Shot(self,shots()["return"])
        room,actor,arm,orb,pivot=inside()
        self.add(room,actor,arm,orb)
        s.play("again",m.Rotate(arm,angle=-.95,about_point=pivot))
        s.play("distance",m.FadeIn(group(bracket(0,FLOOR,.405),txt("间距几乎不变",1.73,-.28,29,G))))
        s.play("boots",m.FadeIn(bracket(-1.65,FLOOR,float(actor.get_bottom()[1]),A)),
               m.FadeIn(txt("脚下悬空",-3.28,-1.16,27,A)))
        s.play("result",m.FadeIn(txt("一起自由下落",1.83,.66,32,V,True)))
        s.finish()

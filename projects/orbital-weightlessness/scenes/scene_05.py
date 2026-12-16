import manimgx as m
from components.lesson import Shot, shots, hold_question
from art import header, cabin, group, ball, arrow, dash, txt, plate, p, G, A, M, V, STEEL, params

class Predict(m.Scene):
    def construct(self):
        header(self,"从舱里看，小球会往哪边偏？","舱内视角 · 示意")
        track=shots()
        s=Shot(self,track["ask"])
        orb=ball(0,.05,.33)
        self.add(cabin(),dash((0,-.57),(0,.94),M),orb)
        for d in (-1,1):
            for j in range(7):
                self.add(plate(4.58*d,.04+(j-3)*.355,.28,.102,STEEL,.012,.29*d))
        condition=group(txt("舱体向右加速",-.94,1.32,32,V,True),arrow((.47,1.32),(2.16,1.32),V))
        s.play("arrow",m.FadeIn(condition))
        s.finish()
        hold_question(self,track["think"])
        s=Shot(self,track["reveal"])
        dx=params()["shift_left"]
        s.play("move",m.Transform(orb,orb.copy().shift(p(-dx,0)),rate_func=lambda u:u*u))
        s.play("answer",m.FadeIn(arrow((-.08,.05),(-dx+.46,.05),G)),
               m.FadeIn(txt("球相对舱体向左偏",0,-.96,32,G,True)))
        s.play("reason",m.FadeIn(txt("球没受这股推力",2.18,.05,29,A)))
        s.finish()

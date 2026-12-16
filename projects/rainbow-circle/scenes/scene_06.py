import manimgx as m
from components.lesson import Shot,shots,hold_question
from visuals import ui,txt,box,rainbow,dot,line,AQUA,MUTED,GOLD

class PredictAHigherSun(m.Scene):
    def construct(self):
        ui(self,6,"想一想：太阳升高，主虹会怎样？")
        t=shots();s=Shot(self,t["ask"])
        xs=[-4.10,0,4.10]
        opts=m.VGroup(*[m.VGroup(box(x,.17,3.54,.74),txt(k,x,.17,28))
            for k,x in zip(["可见弧变长","可见弧不变","可见弧变短"],xs)])
        s.play("question",m.FadeIn(opts),m.FadeIn(txt("仍有受光水滴，地平线条件不变。",0,1.48,31)),
               m.FadeIn(txt("从地面能看到的那一段弧，会怎么变？",0,.86,29,MUTED)))
        s.finish()
        hold_question(self,t["think"])
        s=Shot(self,t["answer"])
        diagram=m.VGroup(box(4.10,.17,3.54,.74,c=AQUA,opacity=1),txt("可见弧变短",4.10,.17,28,AQUA))
        for x,y,k in [(-2.36,-1.23,"太阳较低"),(2.36,-1.51,"太阳升高")]:
            diagram.add(line((x-1.47,-1.07),(x+1.47,-1.07),MUTED,1.55),dot(x,y,GOLD,.037),
                        rainbow(x,y,.91,-1.07,gap=.030,width=3.5),txt(k,x,-1.87,21,MUTED))
        s.play("reveal",m.FadeIn(diagram))
        s.finish()

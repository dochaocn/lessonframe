import manimgx as m
from components.lesson import Shot, shots
from art import header, astronaut, plate, line, arrow, txt, group, bracket, p, A, G, V, M, STEEL

def deck(x):
    g=group(plate(x,-1.49,4.87,.21,STEEL),line((x-2.43,-1.385),(x+2.43,-1.385),A,4))
    for i in range(13):
        g.add(plate(x+(i-6)*.35,-1.49,.182,.05,M,.012,.3))
    return g

class Support(m.Scene):
    def construct(self):
        header(self,"脚底能感觉到什么？","接触示意")
        s=Shot(self,shots()["feet"])
        body,arm,_=astronaut(True)
        person=group(body,arm).scale(.9,about_point=m.ORIGIN).shift(p(-3.77,-.3167))
        self.add(txt("站在地面", -3,1.97,31,V),deck(-3),person)
        s.play("support",m.FadeIn(arrow((-2.83,-1.385),(-2.83,-.42),G)),
               m.FadeIn(txt("地面托住脚",-1.64,-.25,27,G)),m.FadeIn(txt("支持力",-1.64,.37,33,G,True)))
        body,arm,pivot=astronaut()
        arm.rotate(-1.02,about_point=pivot)
        floating=group(body,arm).scale(.9,about_point=m.ORIGIN).shift(p(2.1,.15))
        s.play("float",m.FadeIn(group(txt("漂在舱内",3,1.97,31,V),deck(3),floating)))
        s.play("clear",m.FadeIn(bracket(2.15,-1.385,float(floating.get_bottom()[1]))),
               m.FadeIn(txt("脚离开舱底",4.29,-.25,27,A)))
        s.play("weightless",m.FadeIn(txt("失重",4.29,.37,35,A,True)))
        s.finish()

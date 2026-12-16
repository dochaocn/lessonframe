import manimgx as m
from components.lesson import Shot, shots
from art import header, group, plate, dash, line, bracket, ball, txt, p, G, A, V, M, STEEL, params

def box(x):
    parts=group()
    for d in (-1,1):
        parts.add(plate(x+d*1.31,.59,.116,1.88,STEEL),
                  plate(x+d*1.31,1.46,.18,.21,V))
    return parts.add(plate(x,-.27,2.74,.14,STEEL),line((x-1.37,-.2),(x+1.37,-.2),A,5))

class Drop(m.Scene):
    def construct(self):
        header(self,"如果底板也跟着落呢？","忽略阻力 · 慢放")
        s=Shot(self,shots()["drop"])
        h=params()["initial_gap"]
        left,right=-3.03,3.03
        L,R=ball(left,h+.03,.23),ball(right,h+.03,.23)
        case=box(right)
        self.add(txt("箱子固定",left,1.99,31),txt("箱子自由下落",right,1.99,31),
                 box(left),case,L,R)
        s.play("start",m.FadeIn(group(dash((-5.43,-.2),(5.43,-.2),M),txt("起始高度",0,.115,24,M))))
        a,b=bracket(left+.54,-.2,h-.2),bracket(right+.54,-.2,h-.2)
        s.play("measure",m.FadeIn(a),m.FadeIn(b))
        falling=group(L,R,case,b)
        s.play("fall",m.Transform(falling,falling.copy().shift(p(0,-h)),rate_func=lambda u:u*u),
               m.Transform(a,bracket(left+.54,-.2,-.1999),rate_func=lambda u:u*u))
        s.play("left",m.FadeIn(txt("球碰到底板",left,-.96,32,G,True)))
        s.play("right",m.FadeIn(txt("间距不变",right,-1.86,31,A,True)))
        s.finish()

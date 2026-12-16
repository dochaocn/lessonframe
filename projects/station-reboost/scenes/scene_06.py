import manimgx as m
from art import header, shot, label, group, axes, delta, line, dot, portrait, station, G,A,V,W

class Repeat(m.Scene):
    def construct(self):
        header(self,"为什么一次抬轨还不够？","右图为趋势示意 · 时间压缩")
        self.add(portrait().scale(.75).shift(.63*m.UP),station(-3.15,.81,.724,.27),axes(-.25,5.89),
                 label("那次变轨，最低点升高 "+delta(),-3.42,-1.79,25,W,True))
        s=shot(self,"repeat")
        points=[(-.25,.93),(1.19,-.72),(1.55,.94),(3.38,-.57),(3.74,1.04),(5.56,-.34)]
        for i,key in enumerate(["down","up","again","next","end"]):
            a,b=points[i:i+2]
            fire=i%2==1
            moves=[m.Create(line(a,b,G if fire else A,5),rate_func=m.linear)]
            if fire:
                moves.append(m.FadeIn(group(dot(*a,.09,G),label("点火",b[0],1.48,25,G,True))))
            s.play(key,*moves)
        s.finish()

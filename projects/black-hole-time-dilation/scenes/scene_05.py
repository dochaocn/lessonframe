import math
import manimgx as m
from components.lesson import Shot, shots
from visuals import base, p, txt, spot, seg, clock, FAR, NEAR, MUTED, TANGERINE

class CrossingTheHorizon(m.Scene):
    def construct(self):
        base(self,5,"落进去时，自己的钟不会停")
        s=Shot(self,shots()["horizon"])
        boundary=seg((-2.3,-.18),(-2.3,1.52),NEAR,3.1)
        arrow=m.Arrow(p(2.4,.65),p(-5.75,.65),buff=0,color=MUTED,stroke_width=2)
        ship=m.Polygon(p(-.22,.0),p(.24,.16),p(.14,0),p(.24,-.16),color=FAR,fill_color=FAR,fill_opacity=1).move_to(p(2.2,.65))
        c,hand=clock(5.05,.46,FAR,.60)
        s.play("boundary",m.FadeIn(m.VGroup(boundary,arrow,ship,c,hand,
           txt("事件视界",-2.30,1.81,27,NEAR),txt("随船的钟",5.05,1.55,25,FAR),
           txt("视界内",-4.57,1.30,21,MUTED),txt("视界外",.15,1.30,21,MUTED))))
        s.play("fall",ship.animate(rate_func=m.linear).move_to(p(-4.75,.65)),
               m.Rotate(hand,angle=-math.tau,about_point=p(5.05,.46),rate_func=m.linear))
        signal=m.VGroup(txt("远方接收的信号 · 定性示意",-3.63,-1.36,25,MUTED),
                       seg((-.90,-1.33),(5.87,-1.33),MUTED,1.6))
        for x,col,height in [(-.58,FAR,.43),(.38,"#B6F1C7",.39),(1.69,"#EDAC76",.30),
                             (3.37,"#BB6758",.21),(5.49,"#895151",.14)]:
            signal.add(seg((x,-1.33),(x,-1.33+height),col,5))
        s.play("observed",m.FadeIn(signal))
        s.finish()

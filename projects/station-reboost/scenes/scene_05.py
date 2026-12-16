import manimgx as m
from components.lesson import hold_question, shots
from art import header, params, shot, group, label, line, dash, dot, ring, axes, M,W,V,G,A

class Predict(m.Scene):
    def construct(self):
        header(self,"空气更密时，降到同一下限会更早还是更晚？","不点火 · 其他条件相同 · 趋势示意")
        x0,x1=-3.82,4.24
        y0,y1=1.08,-.78
        x2=x0+(x1-x0)*params()["time_ratio"]
        self.add(axes(x0,5.69),label("起点",-4.76,y0,26,W),label("下限",-4.76,y1,26,W),
                 dash((x0,y1),(5.42,y1),M),dot(x0,y0,.085,W))
        shot(self,"ask").finish()
        hold_question(self,shots()["think"])
        s=shot(self,"reveal")
        s.play("keys",m.FadeIn(group(dash((-.77,1.84),(.11,1.84),V,4),label("原来",.73,1.84,26,V),
                     line((2.29,1.84),(3.13,1.84),A,5),label("更密",3.77,1.84,26,A))))
        split=y0+(y1-y0)*params()["time_ratio"]
        s.play("race",m.Create(dash((x0,y0),(x2,split),V,5),rate_func=m.linear),
               m.Create(line((x0,y0),(x2,y1),A,5),rate_func=m.linear))
        self.add(dot(x2,y1,.085,A),line((x2,y1),(x2,-1.37),A,3))
        s.play("last",m.Create(dash((x2,split),(x1,y1),V,5),rate_func=m.linear))
        self.add(dot(x1,y1,.085,V),line((x1,y1),(x1,-1.37),V,3))
        s.play("result",m.FadeIn(group(ring(x2,y1,.176,G,4),label("更早",x2,-1.75,27,G,True))))
        s.finish()

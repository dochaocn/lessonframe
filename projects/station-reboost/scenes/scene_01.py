import manimgx as m
from art import header, label, line, group, shot, params, delta, portrait, station, p, W,V,M,G,A

class Record(m.Scene):
    def construct(self):
        header(self,"为什么空间站需要定期抬高轨道？","真实记录 · 图形非等比")
        d=params()
        scene=shot(self,"record")
        craft=station(-3.76,.42,.78,.27)
        self.add(portrait().shift(.27*m.UP),craft,label("国际空间站   /   2016 年 2 月 17 日",2.85,1.88,25,V),
                 label("轨道最低点",2.85,1.15,34,W,True),
                 label("变轨前",1.29,.37,27,M),label(f"{d['before_km']} 公里",3.82,.37,36,W,True))
        scene.play("drift",m.Transform(craft,craft.copy().shift(p(.78,.28)),rate_func=m.linear))
        scene.play("after",m.FadeIn(group(label("变轨后",1.29,-.36,27,A),
                       label(f"{d['after_km']} 公里",3.82,-.36,36,A,True))))
        scene.play("difference",m.FadeIn(group(line((.52,-.91),(5.24,-.91)),
                       label("升高  "+delta(),2.85,-1.48,40,G,True))))
        scene.finish()

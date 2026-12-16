import manimgx as m
from art import header, group, shot, label, params, dot, line, arrow, station, p, A,V,G,M

class Drag(m.Scene):
    def construct(self):
        header(self,"这么高，还有空气吗？","跟随空间站 · 粒子放大")
        craft=station(0,.28,.73)
        s=shot(self,"flow")
        self.add(craft,label(f"离地约 {params()['altitude_km']} 公里",-4.57,1.84,26,V))
        s.play("flight",m.FadeIn(group(label("相对空气向右飞行",.05,1.84,28,A,True),
                       arrow((1.83,1.84),(4.94,1.84),A))))
        gas=group()
        for i,(x,y) in enumerate([(1.94,.56),(2.61,.82),(2.94,-.1),(3.56,.35),(4.13,-.36),
                                  (4.72,.53),(5.22,.89),(5.48,-.03),(2.21,-.32),(3.74,1.02)]):
            gas.add(group(dot(x,y,.058 if i%2 else .073,V),line((x+.12,y),(x+.34,y),"#746AB4",2)))
        # 疏开迎面粒子，避免画成穿过太阳翼的粒子。
        target=gas.copy()
        for particle in gas:
            particle.shift(p(.22+.79*(5.66-particle.get_center()[0]),0))
        self.add(gas)
        s.play("gas",m.Transform(gas,target,rate_func=m.linear))
        s.play("push",m.FadeIn(group(arrow((-2.03,.29),(-5.36,.29),G),
                    label("空气阻力",-3.72,.84,29,G,True),label("气体粒子",4.07,-.81,25,V))))
        s.finish()
        s=shot(self,"loss")
        s.play("energy",m.FadeIn(label("轨道能量减少",-2.18,-1.54,33,G,True)))
        s.play("lower",m.FadeIn(group(arrow((-.64,-1.54),(.64,-1.54),M),
                                     label("平均高度下降",2.18,-1.54,33,A,True))))
        s.finish()

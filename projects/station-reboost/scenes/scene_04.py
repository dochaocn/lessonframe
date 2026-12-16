import math
import manimgx as m
from art import header, params, shot, group, label, earth, broken, curve, line, dot, ring, beacon, dash, arrow, A,V,G,M

class Boost(m.Scene):
    def construct(self):
        header(self,"怎么把轨道的最低点抬高？","瞬时加速 · 时间压缩 · 高度差放大")
        d=params()
        x,y=-2.97,.14
        ra,r0,r1=d["apogee"],d["old_perigee"],d["new_perigee"]
        def pos(rad,t):
            return x+(rad-ra)/2-(rad+ra)*math.cos(math.pi*t)/2,y+math.sqrt(rad*ra)*math.sin(math.pi*t)
        left=pos(r0,0)
        self.add(earth(x,y,.79),broken(lambda t:pos(r0,2*t)),dash((.72,1.81),(1.54,1.81),V,4),
                 label("原轨道",2.31,1.81,25,V))
        s=shot(self,"burn")
        ship=beacon(*left)
        s.play("identify",m.FadeIn(ship),m.FadeIn(group(dot(x+r0,y,.082,V),
                 label("最高点",-5.68,-.47,25,M),label("最低点",-.92,-.46,25,V))))
        cue=arrow((-5.13,.37),(-5.13,1.82),G)
        s.play("fire",m.FadeIn(group(cue,ring(*left,.193,G,3),
               label("在最高点顺向点火",3.06,.82,34,G,True))))
        s.play("gain",m.FadeIn(label("轨道能量增加",3.06,.02,30,M)))
        s.finish()
        s=shot(self,"coast")
        track=curve(lambda t:pos(r1,t),A,5)
        s.play("trace",m.Create(track,rate_func=m.linear),m.MoveAlongPath(ship,track,rate_func=m.linear),
               m.FadeIn(group(line((3.62,1.81),(4.44,1.81),A,4),label("新轨道",5.23,1.81,25,A))))
        s.play("compare",m.FadeIn(group(line((x+r0+.03,y),(x+r1-.11,y),G,5),
               line((.85,-.56),(5.29,-.56)),label("对侧最低点升高",3.06,-1.23,36,A,True))))
        s.finish()

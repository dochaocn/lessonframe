import math
import manimgx as m
from components.lesson import Shot, shots
from visuals import base, p, clock, txt, number, seg, params, rate, FAR, NEAR, MUTED

class CompareClocks(m.Scene):
    def construct(self):
        base(self,2,"同一次比较，两种读数")
        s=Shot(self,shots()["compare"])
        data=params()
        far_t=data["distant_seconds"]
        near_t=far_t*rate(data["near_r_over_rs"])
        left,right=-3.05,3.05
        visuals=[]; moves=[]
        for x,c,tag,t in [(left,FAR,"足够远的钟",far_t),(right,NEAR,"黑洞外悬停钟",near_t)]:
            face,hand=clock(x,.58,c)
            dig=number(x+.13,-.75,c)
            visual=m.VGroup(face,hand,txt(tag,x,1.88,31,c),dig,txt("秒",x+.54,-.77,23,c),
                            seg((x-1.75,-1.26),(x+1.75,-1.26),MUTED,1.6))
            visuals.append(visual)
            line=seg((x-1.75,-1.26),(x-1.74+3.49*t/far_t,-1.26),c,6)
            moves += [m.Rotate(hand,angle=-math.tau*t/far_t,about_point=p(x,.58),rate_func=m.linear),
                      m.UpdateFromAlphaFunc(dig,lambda obj,a, t=t: obj.set_value((t/6)*math.floor(6*a+1e-8)),rate_func=m.linear),
                      m.Create(line,rate_func=m.linear)]
        s.play("start",*[m.FadeIn(o) for o in visuals])
        self.add(txt("计数示意",5.43,-1.78,20,MUTED))
        s.play("run",*moves)
        s.play("result",m.FadeIn(txt("远方 12 秒  ︱  近处 6 秒",0,-1.78,31,NEAR)))
        s.finish()

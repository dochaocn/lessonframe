import math
import manimgx as m
from art import header, shot, params, ring, beacon, earth, broken, curve, axes, label, dash, line, group, A,V,G

class Compare(m.Scene):
    def construct(self):
        header(self,"如果不点火，轨道会怎样变化？","时间压缩 · 高度差放大")
        x,y=-3.48,.13
        d=params()
        r=d["r_start"]
        def path(t,loss=0,turns=1):
            theta=t*math.tau*turns
            return x+(r-t*loss)*math.sin(theta),y+(r-t*loss)*math.cos(theta)
        start=(.15,.83)
        ref=ring(x,y+r,.111,V,4)
        self.add(earth(x,y,.88),broken(path),ref,axes(.15,5.84),
                 dash((2.27,1.84),(2.88,1.84),V,4),label("无阻力",3.53,1.84,24,V))
        s=shot(self,"ideal")
        s.play("circle",m.Rotate(ref,angle=-math.tau,about_point=[x,y,0],rate_func=m.linear),
               m.Create(dash(start,(5.55,.83),V,3),rate_func=m.linear))
        s.finish()
        s=shot(self,"decay")
        marker=beacon(x,y+r)
        s.play("legend",m.FadeIn(group(line((4.38,1.84),(4.9,1.84),A,4),
                  label("有阻力",5.55,1.84,24,A))),m.FadeIn(marker))
        track=curve(lambda t:path(t,r-d["r_end"],d["turns"]),n=360)
        s.play("spiral",m.Create(track,rate_func=m.linear),m.MoveAlongPath(marker,track,rate_func=m.linear),
               m.Create(line(start,(5.55,-.82),A,5),rate_func=m.linear))
        s.play("gap",m.FadeIn(group(line((5.55,-.79),(5.55,.8),G,3),
                *[line((5.42,z),(5.68,z),G,3) for z in (-.79,.8)],label("高度差",4.76,.08,25,G))))
        s.finish()

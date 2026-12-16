import math
import numpy as np
import manimgx as m
from components.lesson import Shot, shots
from visuals import ui, p, txt, line, dot, sat, curve, params, FLOW, GRAV, MUTED

class OneSecondOfOrbit(m.Scene):
    def construct(self):
        ui(self,4,"放大一秒，看清轨道怎样弯")
        s=Shot(self,shots()["zoom"])
        d=params()
        r=1000*(d["radius_earth_km"]+d["height_km"])
        v=math.sqrt(d["mu_m3_s2"]/r); angle=v/r*d["delta_t_s"]
        sag=2*r*math.sin(angle/2)**2
        left,right=-5.35,1.45
        hi,low=.60,-.80
        grid=m.VGroup()
        for x in np.linspace(left,right,8):
            grid.add(line((x,low-.27),(x,hi+.49),"#21384E",1))
        for y in np.linspace(low-.27,hi+.49,5):
            grid.add(line((left,y),(right,y),"#21384E",1))
        straight=line((left,hi),(right,hi),MUTED,2.1)
        origin=dot(left,hi,FLOW,.067); obj=sat(left,hi,.55)
        s.play("ruler",m.FadeIn(m.VGroup(grid,straight,origin,obj,txt("起点",left,1.30,24,MUTED))),
              m.FadeIn(txt(f"高度约 {d['height_km']} 公里",3.9,1.47,33)))
        points=[]
        for u in np.linspace(0,1,95):
            z=u*angle
            points.append((left+(right-left)*math.sin(z)/math.sin(angle),hi+(low-hi)*(math.sin(z/2)/math.sin(angle/2))**2))
        path=curve(points,FLOW,4.9)
        s.play("shift",m.Create(path,rate_func=m.linear),m.MoveAlongPath(obj,path,rate_func=m.linear),
               m.FadeIn(txt(f"沿轨道前进约 {v*d['delta_t_s']/1000:.2f} 公里",3.92,.74,28,FLOW)))
        gap=m.VGroup(line((right,hi),(right,low),GRAV,2.5),dot(right,hi,MUTED,.061),
                    txt(f"向内偏离约 {sag:.2f} 米",3.92,-.10,29,GRAV))
        s.play("gap",m.FadeIn(gap))
        s.play("condition",m.FadeIn(txt("灰：无引力切线   青：有引力的轨道",-.77,-1.52,25,MUTED)),
               m.FadeIn(txt("竖向偏离已放大",3.91,-1.25,25,MUTED)))
        s.finish()

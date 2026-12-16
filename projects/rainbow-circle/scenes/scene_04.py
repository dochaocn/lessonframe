import math
import numpy as np
import manimgx as m
from components.lesson import Shot,shots
from visuals import p,ui,txt,eye,dot,arc,arrow,line,path,rainbow,RED,VIOLET,AQUA,MUTED

class SpinAnAngleAroundTheAxis(m.Scene):
    def construct(self):
        ui(self,4,"同一个角度，绕着轴转一圈")
        s=Shot(self,shots()["cone"])
        ax,ay=-5.02,.15; x,y=-.50,.15; wx,hy=.66,1.50
        def rim(t):return (x+wx*math.cos(t),y+hy*math.sin(t))
        A=eye(ax,ay,.33)
        axis=arrow((ax+.20,ay),(x+.68,y),MUTED)
        initial=line((ax,ay),rim(math.pi/2),RED,4)
        left=m.VGroup(A,axis,txt("背太阳轴",-2.62,-.14,22,MUTED),initial)
        s.play("cone_axis",m.FadeIn(left),m.FadeIn(txt("从侧边看：圆锥投影",3.42,1.62,30)))
        rimpath=path([rim(t) for t in np.linspace(math.pi/2,math.pi/2+math.tau,116)],RED,3)
        pointer=initial.copy()
        self.add(pointer)
        s.play("sweep",m.Create(rimpath,rate_func=m.linear),
            m.UpdateFromAlphaFunc(pointer,lambda o,t:o.put_start_and_end_on(p(ax,ay),p(*rim(math.pi/2+math.tau*t))),rate_func=m.linear),
            m.FadeOut(initial))
        spokes=m.VGroup(*[line((ax,ay),rim(t),"#814A6C",1.8) for t in np.linspace(0,math.tau,10,endpoint=False)])
        beads=m.VGroup(*[dot(*rim(t),RED,.076) for t in [.24,.93,1.60,2.90,3.71,4.71,5.75]])
        s.play("drops",m.FadeIn(m.VGroup(spokes,beads)),m.FadeIn(txt("每条视线与轴的夹角相同",3.42,1.01,29,AQUA)))
        front=rainbow(3.65,-.39,1.10,gap=.037,width=4.6)
        s.play("face",m.FadeIn(m.VGroup(front,dot(3.65,-.39,MUTED),txt("从眼睛朝轴看：圆",3.65,-1.82,26))))
        s.finish()

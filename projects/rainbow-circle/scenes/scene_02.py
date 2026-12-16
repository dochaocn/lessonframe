import manimgx as m
from components.lesson import Shot,shots
from visuals import p,ui,txt,ray,path,line,params,RED,VIOLET,SUN,AQUA,MUTED

class FollowOneDroplet(m.Scene):
    def construct(self):
        ui(self,2,"一颗水滴里的三次转向")
        s=Shot(self,shots()["droplet"])
        d=params(); cx,cy,r=-2.44,.23,1.52
        def point(z):return (cx+r*float(z[0]),cy+r*float(z[1]))
        def get(n):
            P,Q,S,e=ray(n)
            return [(-5.76,point(P)[1]),point(P),point(Q),point(S),point(S+e*.74)]
        points=get(d["n_red"]); vio=get(d["n_violet"])
        drop=m.Circle(radius=r,color="#94D7FF",fill_color="#275985",fill_opacity=.49,stroke_width=2.9).move_to(p(cx,cy))
        s.play("drop",m.FadeIn(drop),m.FadeIn(txt("阳光",-5.40,1.97,25,SUN)),
               m.FadeIn(txt("球形水滴 · 剖面",3.63,1.67,31,AQUA)))
        s.play("enter",m.Create(path(points[:3],SUN)),m.FadeIn(txt("① 进入水滴：折射",3.63,1.01,29,SUN)))
        s.play("reflect",m.Create(path(points[2:4],RED)),m.FadeIn(txt("② 在水滴内部反射一次",3.63,.41,29)))
        s.play("exit",m.Create(path(points[3:],RED)),m.FadeIn(txt("③ 离开水滴：再次折射",3.63,-.16,29)))
        s.play("color",m.Create(path(vio,VIOLET,2.7)),m.FadeIn(txt("红光和紫光的出射方向略不同",3.59,-.98,27,VIOLET)))
        s.finish()

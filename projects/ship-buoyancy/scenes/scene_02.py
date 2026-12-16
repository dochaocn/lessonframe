import manimgx as m
from components.lesson import Shot,shots
from visuals import ui,txt,water,arrow,seg,p,rect,AQUA,GOLD,MUTED,EDGE

class PressureMakesBuoyancy(m.Scene):
    def construct(self):
        ui(self,2,"水越深，推得越用力")
        s=Shot(self,shots()["pressure"])
        x=-2.61
        fluid=water(x,1.65,5.50,3.48)
        tank=m.VGroup(seg((-5.36,1.65),(-5.36,-1.83)),seg((.14,1.65),(.14,-1.83)),seg((-5.36,-1.83),(.14,-1.83)))
        obj=rect(x,.16,1.4,.86,"#DCEBF2","#4E7189")
        s.play("tank",m.FadeIn(m.VGroup(fluid,tank,obj,txt("水面",-4.65,1.90,24,MUTED),txt("浸没的方块",x,.16,24))))
        # Equal lengths at the same depth (right arrows mirror left).
        sides=m.VGroup(arrow((-4.16,.28),(-3.32,.28)),arrow((-1.06,.28),(-1.90,.28)),
                      arrow((-4.36,-.13),(-3.32,-.13)),arrow((-.86,-.13),(-1.90,-.13)))
        s.play("sides",m.FadeIn(sides),m.FadeIn(txt("同深度：左右抵消",3.31,1.27,31,MUTED)))
        vertical=m.VGroup(*[arrow((x+dx,1.13),(x+dx,.615),GOLD) for dx in [-.42,0,.42]],
                         *[arrow((x+dx,-1.37),(x+dx,-.29),AQUA) for dx in [-.42,0,.42]])
        s.play("vertical",m.FadeIn(vertical),m.FadeIn(txt("底面更深，向上的推力更大",3.32,.45,31)))
        s.play("net",m.FadeIn(m.VGroup(arrow((3.31,-1.45),(3.31,-.08),AQUA,5),
                  txt("合力向上：浮力",3.31,-1.75,32,AQUA))))
        s.finish()

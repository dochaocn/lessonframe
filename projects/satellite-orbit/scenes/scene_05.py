import manimgx as m
from components.lesson import Shot, shots
from visuals import ui, earth, ring, txt, box, FLOW, GRAV, MUTED

class AirDragChangesTheOrbit(m.Scene):
    def construct(self):
        ui(self,5,"现实里的轨道，不一定永久不变")
        s=Shot(self,shots()["drag"])
        lx,rx,y=-3.09,3.09,-.02
        a=ring(lx,y,1.25,FLOW,3); b=ring(rx,y,1.25,FLOW,3)
        atm=ring(rx,y,.97,GRAV,8,.36)
        art=m.VGroup(box(lx,.02,5.36,3.83),box(rx,.02,5.36,3.83),earth(lx,y,.78),
                    earth(rx,y,.78),a,b,txt("理想真空",lx,1.54,31,FLOW),txt("近地轨道遇到稀薄大气",rx,1.54,31,GRAV))
        s.play("pairs",m.FadeIn(art))
        target=ring(rx,y,.82,GRAV,3)
        s.play("decay",m.FadeIn(atm),m.Transform(b,target),
               m.FadeIn(txt("不必一直开着发动机",lx,-1.54,24,MUTED)),
               m.FadeIn(txt("阻力让轨道逐渐衰减",rx,-1.54,24,GRAV)))
        s.play("note",m.FadeIn(txt("时间压缩 · 轨道大小仅作示意",0,-2.0,17,MUTED)))
        s.finish()

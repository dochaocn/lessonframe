import manimgx as m
from components.lesson import Shot,shots
from visuals import ui,txt,water,arrow,seg,p,rect,dot,params,AQUA,GOLD,MUTED,EDGE

class DisplacedWater(m.Scene):
    def construct(self):
        ui(self,3,"把排开的水接起来")
        s=Shot(self,shots()["overflow"])
        d=params(); V=d["displaced_l"]; mass=V*d["density_kg_m3"]/1000
        fluid=water(-3.57,.75,3.32,2.34)
        tank=m.VGroup(seg((-5.23,1.06),(-5.23,-1.59)),seg((-1.91,.75),(-1.91,-1.59)),seg((-5.23,-1.59),(-1.91,-1.59)),
                      seg((-1.92,.75),(-1.36,.66),MUTED,3),seg((-1.36,.66),(-1.10,.43),MUTED,3))
        cup=m.VGroup(seg((-1.52,.20),(-1.39,-1.43)),seg((.03,.20),(-.11,-1.43)),seg((-1.39,-1.43),(-.11,-1.43)))
        sample=rect(-3.58,1.28,.75,.61,"#E4EEF3","#64839D",1,2.1)
        s.play("setup",m.FadeIn(m.VGroup(fluid,tank,cup,sample,txt("溢水杯",-4.63,1.88,24,MUTED),txt("收集杯",-.71,-1.77,23,MUTED))))
        sliver=rect(-.74,-1.38,1.29,.10,"#428DC7","#428DC7",.77,0)
        target=rect(-.74,-1.10,1.29,.66,"#428DC7","#428DC7",.77,0)
        stream=m.VGroup(seg((-1.16,.48),(-.98,.19),AQUA,2.3),seg((-.98,.19),(-.90,-.79),AQUA,2.3))
        self.add(sliver)
        s.play("dip",m.Succession(m.Wait(.82),m.FadeIn(stream),m.FadeOut(stream)),
               sample.animate(rate_func=m.linear).shift(p(0,-1.59)),m.Succession(m.Wait(.82),m.Transform(sliver,target)))
        s.play("measure",m.FadeIn(m.VGroup(txt(f"{V:.2f} L 淡水",3.26,1.39,37,AQUA),
          txt(f"质量 {mass:.2f} kg",3.26,.63,33),txt(f"重量约 {mass*d['g_n_kg']:g} N",3.26,-.11,33,GOLD))))
        s.play("law",m.FadeIn(txt("浮力 = 排开的液体的重量",3.28,-1.22,32,AQUA)))
        s.finish()

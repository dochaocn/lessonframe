import manimgx as m
from components.lesson import Shot,shots
from visuals import ui,txt,p,water,ship,cargo,params,seg,AQUA,GOLD,MUTED

class FullSizeShip(m.Scene):
    def construct(self):
        ui(self,6,"总质量一万吨，要排开多少淡水？")
        s=Shot(self,shots()["tonnes"])
        d=params(); total=d['ship_total_mass_t']; volume=total*1000/d['freshwater_kg_m3']
        x=-3.48
        sea=water(x,-.29,5.60,1.56)
        hull=ship(x,.10,.93)
        s.play("form",m.FadeIn(m.VGroup(sea,hull)),m.FadeIn(txt("初始工况 · 含船和货物",3.01,1.71,29,MUTED)))
        info=m.VGroup(txt(f"{total:,} 吨船  →  {total:,} 吨排水",3.02,1.04,30,AQUA),
                      txt(f"淡水排水体积约 {volume:,.0f} m³",3.02,.32,33))
        s.play("math",m.FadeIn(info))
        boxes=m.VGroup(*[cargo(x+u,.56,.87,GOLD) for u in [-.24,.33,.88]])
        s.play("cargo",m.FadeIn(boxes,shift=p(0,-.65)),hull.animate.shift(p(0,-.37)),
               m.FadeIn(txt("船变重，吃水变深",3.01,-.45,31,GOLD)))
        s.play("limit",m.FadeIn(txt("实际装载须留足干舷，不能超过载重线要求。",2.67,-1.45,23,MUTED)))
        s.finish()

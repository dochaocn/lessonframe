import manimgx as m
from components.lesson import Shot, shots
from visuals import ui, txt, water, block, ship, p, AQUA, GOLD, MUTED

class HeavyShipFloats(m.Scene):
    def construct(self):
        ui(self,1,"为什么万吨轮船不会沉入海底？")
        s=Shot(self,shots()["hook"])
        sea=water(0,-.25,11.88,1.70)
        iron=block(-3.56,.29,.71,.58)
        boat=ship(2.12,.73,.86)
        s.play("open",m.FadeIn(sea),m.FadeIn(m.VGroup(iron,boat)))
        s.play("compare",iron.animate.shift(p(0,-1.28)),boat.animate.shift(p(0,-.67)),
               m.FadeIn(txt("铁块沉到水面下",-3.61,1.64,29,GOLD)),
               m.FadeIn(txt("钢制轮船停在水面",2.69,1.66,29,AQUA)))
        s.play("ask",m.FadeIn(txt("关键不只是重不重，还要看排开多少水。",.70,-1.57,32)))
        s.finish()

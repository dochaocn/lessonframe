from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"同一颗恒星，两条对照光路","只改变有无扰动空气")
        s=q(self)
        for dx,k in [(-3.14,"真空"),(3.14,"扰动空气")]: self.add(panel(dx,.32,5.62,2.53,opacity=.39),ball(dx-1.77,.36,.14),scope(dx+1.81,.36,.59),txt(k,dx,1.70,29,C,True))
        for z in [-.13,0,.13]: self.add(gline((-4.72,.36+z),(-1.89,.36+z)),polyline([(1.52,.36+z),(2.61,.36+z),(3.65,.37-z*.67),(4.40,.37-z*.44)],G,2.25))
        a,ra=meter(-3.14,-1.52,4.13);b,rb=meter(3.14,-1.52,4.13);self.add(a,b)
        s.play("a1",m.FadeIn(layer(3.12,.36,1.20,1.49)))
        s.play("a2",rb(swing));s.finish()

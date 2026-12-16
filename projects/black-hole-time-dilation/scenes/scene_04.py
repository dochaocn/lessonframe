import numpy as np
import manimgx as m
from components.lesson import Shot, shots
from visuals import p, base, txt, spot, seg, params, rate, FAR, NEAR, MUTED, EDGE

class RateAndRadius(m.Scene):
    def construct(self):
        base(self,4,"离黑洞越近，悬停的钟越慢")
        s=Shot(self,shots()["metric"])
        d=params()
        def x(r): return -5.48+(r-1)*1.61
        def y(v): return -1.16+2.48*v
        axes=m.VGroup(seg((x(1),y(0)),(x(5),y(0)),MUTED),
                       seg((x(1),y(0)),(x(1),y(1)+.16),MUTED),
                       txt("相对钟速",-4.75,1.76,26,MUTED),
                       txt("距离 / 视界半径",-.09,-1.83,25,MUTED))
        for v in [0,.5,1]:
            yy=y(v)
            if v>0: axes.add(seg((x(1),yy),(x(5),yy),EDGE,1.2))
            axes.add(txt(f"{v:g}",-5.85,yy,21,MUTED))
        for r in [1,2,3,4,5]:
            axes.add(txt(str(r),x(r),y(0)-.26,21,MUTED))
        axes.add(txt("视界",-5.44,-1.91,21,NEAR))
        s.play("coordinates",m.FadeIn(axes))
        curve=m.VMobject(color=FAR,stroke_width=5)
        curve.set_points_as_corners([p(x(float(r)),y(rate(float(r)))) for r in np.linspace(1.012,5,135)])
        s.play("curve",m.Create(curve))
        pos=d["r_over_rs"]
        pts=m.VGroup(spot(x(pos[0]),y(rate(pos[0])),NEAR,.10),spot(x(pos[1]),y(rate(pos[1])),NEAR,.10),
            txt(f"4/3 → {rate(pos[0]):.2f}",x(pos[0])+.74,y(rate(pos[0]))-.29,23,NEAR),
            txt(f"2 → {rate(pos[1]):.2f}",x(pos[1])+.82,y(rate(pos[1]))-.19,23,NEAR))
        s.play("mark",m.FadeIn(pts))
        eq=m.MathTex(r"\frac{\Delta\tau}{\Delta t}=\sqrt{1-\frac{r_s}{r}}",font_size=47,color=FAR).move_to(p(3.77,.36))
        bits=m.VGroup(txt("悬停钟相对远方的速率",3.8,1.14,27,MUTED),eq,
                      txt("r：到黑洞中心的距离",3.80,-.54,24),
                      txt("rₛ：事件视界的半径",3.80,-.94,24),
                      txt("无自转黑洞 · r > rₛ",3.8,-1.59,23,NEAR))
        s.play("formula",m.FadeIn(bits))
        s.finish()

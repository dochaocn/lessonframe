import manimgx as m
from components.lesson import Shot, shots
from visuals import base, txt, spot, seg, params, FAR, NEAR, MUTED

class ReceivedFlashes(m.Scene):
    def construct(self):
        base(self,3,"把钟的滴答换成闪光")
        s=Shot(self,shots()["signals"])
        d=params()
        def x(i): return -2.26+i*1.22
        background=m.VGroup(txt("远方接收时间 · 第一束对齐比较",-1.14,1.78,28,MUTED))
        for y in (.77,-.56):
            background.add(seg((x(0),y),(x(6)+.2,y),MUTED,2))
            for i in range(7):
                background.add(seg((x(i),y-.08),(x(i),y+.08),MUTED,1.2))
                if y<0: background.add(txt(str(i),x(i),y-.37,22,MUTED))
        background.add(txt("远钟发出",-4.56,.77,32,FAR),txt("近钟发出",-4.56,-.56,32,NEAR),
                       txt("秒",x(6)+.43,-.94,21,MUTED))
        s.play("axis",m.FadeIn(background))
        for key,y,c,step in [("far",.77,FAR,d["far_signal_interval_s"]),("near",-.56,NEAR,d["near_signal_interval_s"])]:
            marks=[m.FadeIn(m.VGroup(spot(x(i),y,c,.10),seg((x(i),y+.11),(x(i),y+.32),c,2.8))) for i in range(0,7,step)]
            s.play(key,m.Succession(*marks))
        measure=m.VGroup()
        for y,c,n in [(1.25,FAR,1),(-1.31,NEAR,2)]:
            measure.add(seg((x(0),y),(x(n),y),c,1.8),
                        seg((x(0),y-.08),(x(0),y+.08),c,1.8),
                        seg((x(n),y-.08),(x(n),y+.08),c,1.8),
                        txt(f"{n} 秒",(x(0)+x(n))/2,y+(.18 if n==1 else -.23),23,c))
        s.play("interval",m.FadeIn(measure))
        s.finish()

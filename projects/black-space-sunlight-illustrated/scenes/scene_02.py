from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"近真空：看光束侧面","同一光源 · 同一观察点")
        self.add(eye(0,-1.42));s=q(self)
        s.play("a1",m.FadeIn(source()))
        s.play("a2",m.FadeIn(GROUP(dash((0,-1.15),(0,1.26),V,2.2),card("看过去的方向","很少有光从这里进眼",3.55,-1.44,C,5.1))))
        s.finish()

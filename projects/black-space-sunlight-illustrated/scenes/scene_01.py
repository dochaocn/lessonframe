from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"为什么有阳光的太空看起来还是黑的？","一处亮，是因为这条视线收到了光")
        self.add(ball(-4.53,.53,.72),world(-.60,-.36,1.31),eye(4.27,-.65));s=q(self)
        s.play("a1",m.FadeIn(GROUP(gline((-3.65,.43),(-1.84,-.07)),txt("阳光照亮地球",-2.72,1.37,25,G,True))))
        s.play("a2",m.FadeIn(GROUP(dash((4.12,-.42),(2.42,1.29),V,2.4),txt("这片背景暗",2.69,1.51,26,V,True))))
        s.finish()

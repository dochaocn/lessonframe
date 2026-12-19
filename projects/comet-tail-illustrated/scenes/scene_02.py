from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"一种彗核，两种常见的尾巴","立体近景 · 非实际颜色比例")
        self.add(ball(-5.17,.05,.57),ball(-2.65,-.13,.51,["#F0F0D5","#899BA6","#263348"],"rock"));s=q(self)
        s.play("a1",m.FadeIn(GROUP(gline((-4.27,.20),(-3.11,.03)),txt("受热、释放气体与尘粒",-3.55,1.32,24,G,True))))
        s.play("a2",m.FadeIn(GROUP(comet(-2.65,-.13,0,1.19,False),txt("离子尾",1.31,-.55,25,C,True))))
        s.play("a3",m.FadeIn(GROUP(comet(-2.65,-.13,0,1.17),txt("弯曲尘尾",1.40,1.54,25,G,True))))
        s.finish()

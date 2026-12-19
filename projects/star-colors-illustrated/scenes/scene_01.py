from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"为什么恒星有红色，也有蓝色？","同一显示尺寸 · 非观测照片")
        self.add(ball(-3.08,-.14,1.02,RED),ball(3.08,-.14,1.02,BLUE));s=q(self)
        s.play("a1",m.FadeIn(GROUP(txt("偏红",-3.08,-1.82,28,O,True),txt("偏蓝白",3.08,-1.82,28,C,True))))
        s.play("a2",m.FadeIn(GROUP(txt("通常较冷",-3.08,1.50,26,O,True),txt("通常较热",3.08,1.50,26,C,True))))
        s.finish()

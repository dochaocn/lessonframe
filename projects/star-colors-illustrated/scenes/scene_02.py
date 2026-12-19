from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"连续光谱：颜色多，比例不同","颜色的显示只作示意")
        self.add(ball(-4.51,.79,.36,RED),ball(-4.51,-.77,.36,BLUE),band(.30,.79,6.80,.30,-1),band(.30,-.77,6.80,.30,1),txt("短波（蓝）",-3.08,-1.43,23,C),txt("长波（红）",3.51,-1.43,23,O));s=q(self)
        s.play("a1",m.FadeIn(txt("偏红，也保留了一些蓝光",.22,1.50,25,O,True)))
        s.play("a2",m.FadeIn(txt("偏蓝白，也仍然有红光",.22,-.13,25,C,True)))
        s.play("a3",m.FadeIn(txt("本色来自可见光混合",.22,-2.06,26,W,True)))
        s.finish()

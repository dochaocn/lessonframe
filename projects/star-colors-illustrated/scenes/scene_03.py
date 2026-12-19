from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"温度升高，光谱的峰移向短波","理想黑体 · 两曲线各自归一化")
        self.add(line((-4.65,-1.30),(4.5,-1.30),M,2),line((-4.65,-1.30),(-4.65,1.51),M,2),txt("相对强度",-5.31,1.38,20,M),band(-.895,-1.45,3.22,.175),txt("可见范围",-.89,-1.82,22,V),txt("波长增加",4.23,-1.79,22,M));s=q(self)
        s.play("a1",m.FadeIn(GROUP(spectrum(3500,O),txt("3500 K",2.71,1.58,24,O,True))))
        s.play("a2",m.FadeIn(GROUP(spectrum(10000,C),txt("10000 K",-3.64,1.59,24,C,True))))
        s.play("a3",m.FadeIn(txt("峰值的位置 ≠ 眼睛看到的单一颜色",.03,-2.30,23,W,True)))
        s.finish()

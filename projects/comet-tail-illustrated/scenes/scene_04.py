from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"接近太阳，离开太阳，尾巴都背日","两次观察 · 黄色箭头表示速度")
        for dx,n in [(-3.32,"接近太阳"),(3.10,"离开太阳")]: self.add(ball(dx-1.15,.04,.49),comet(dx+.26,.04,0,.63,False),txt(n,dx,1.50,27,V,True))
        s=q(self)
        s.play("a1",m.FadeIn(GROUP(tip((-2.68,.38),(-4.49,.67),G),tip((3.47,.43),(4.98,.91),G))))
        s.play("a2",m.FadeIn(card("大体背向太阳","并非一律拖在后面",0,-1.51,C,5.68)))
        s.finish()

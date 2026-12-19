from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"加入空气：散射光能到侧面","固定光源和观察者")
        self.add(source(),eye(0,-1.42));s=q(self)
        s.play("a1",m.FadeIn(gas(0,.54)))
        s.play("a2",m.FadeIn(GROUP(gline((0,.54),(0,-1.14),C),tip((0,.54),(0,-1.14),C),tip((0,.54),(-1.62,1.57),C),tip((0,.54),(1.69,1.61),C))))
        s.play("a3",m.FadeIn(card("空气分子散射光","蓝色那部分更容易散开",3.46,-1.44,C,5.13)))
        s.finish()

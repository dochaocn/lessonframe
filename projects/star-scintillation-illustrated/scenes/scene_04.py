from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"视盘较宽，合起来就常常更稳","大小夸张 · 同一相对量尺")
        self.add(ball(-3.30,.36,.162),ball(3.16,.36,.89,["#FFE9B0","#D29B6E","#40365D"],"planet"),txt("恒星：近似点",-3.3,1.76,29,G,True),txt("行星：视盘较宽",3.16,1.76,29,C,True))
        a,ra=meter(-3.3,-1.48,4.13);b,rb=meter(3.16,-1.48,4.13);self.add(a,b);s=q(self)
        marks=GROUP(*(dot(x,y,G,.095) for x,y in [(2.92,.70),(3.52,.41),(3.08,.04)]))
        s.play("a1",m.FadeIn(marks))
        def f(t,i): return .59+.25*math.sin(4.3*math.pi*t+i*1.84)
        s.play("a2",ra(swing),rb(lambda t:sum(f(t,i) for i in range(3))/3),*(m.UpdateFromAlphaFunc(o,lambda z,t,i=i:z.set_opacity(.28+.75*f(t,i)),rate_func=m.linear) for i,o in enumerate(marks)))
        s.play("a3",m.FadeIn(txt("低仰角时，行星也可能闪",0,-2.16,22,V,True)))
        s.finish()

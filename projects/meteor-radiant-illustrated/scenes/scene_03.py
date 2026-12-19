from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"迎面看：由远到近，投影向外","两图同一束流星的几何示意")
        self.add(lanes(-3.28,.25,4.54),line((0,1.7),(0,-2.02),L,2),txt("侧面：近乎平行",-3.1,1.74,27,V,True),txt("迎面：逐点投影",3.2,1.74,27,C,True))
        s=q(self);x,y=3.26,.18
        s.play("a1",m.FadeIn(GROUP(tip((-4.66,.03),(-1.55,-.25),G),ring(x,y,.10,V,2))))
        an=[]
        for a,b in RAYS:
            e=dot(x+.84*a,y+.84*b,G,.059); d=line((x+.61*a,y+.61*b),(x+.84*a,y+.84*b),G,3.5); self.add(d,e)
            def dfn(o,t,a=a,b=b):
                k=1.6/(1.90-1.27*t);o.put_start_and_end_on(p(x+.72*k*a,y+.72*k*b),p(x+k*a,y+k*b))
            def efn(o,t,a=a,b=b):
                k=1.6/(1.90-1.27*t);o.move_to(p(x+k*a,y+k*b))
            an.extend([m.UpdateFromAlphaFunc(e,efn,rate_func=m.linear),m.UpdateFromAlphaFunc(d,dfn,rate_func=m.linear)])
        s.play("a2",*an);s.finish()

from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"绕行时，速度和尾巴各看一个方向","同一太阳 · 彗尾方向示意")
        cx,cy=-2.78,-.51; r=2.32; self.add(ball(cx,cy,.59),ring(cx,cy,r,L,2,.58))
        a=-.51; x,y=cx+r*math.cos(a),cy+r*math.sin(a); z=comet(x,y,a,.67,False)
        v=tip((.15,0),(.16,1.00),V); v.rotate(a,about_point=p(0,0)).shift(p(x,y));self.add(z,v);s=q(self)
        last=[a]
        def drive(o,t):
            b=a+.99*t; d=b-last[0]; h,k=cx+r*math.cos(b),cy+r*math.sin(b)
            u,w=cx+r*math.cos(last[0]),cy+r*math.sin(last[0])
            o.rotate(d,about_point=p(u,w)).shift(p(h-u,k-w));last[0]=b
        self.remove(z,v); both=GROUP(z,v);self.add(both)
        s.play("a1",m.UpdateFromAlphaFunc(both,drive,rate_func=m.linear))
        s.play("a2",m.FadeIn(card("紫：沿轨道的运动","青：径向大致背日",3.47,-1.59,C)))
        s.finish()

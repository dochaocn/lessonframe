from art import *
class Part(m.Scene):
    def construct(self):
        hdr(self,"固定镜口，经过的光却会聚散","把光束变化放慢 · 定性模拟")
        self.add(ball(-5.23,.14,.22),scope(4.97,.14,.91));s=q(self)
        for x in [-2.73,-.98,.70]: self.add(layer(x,.17,1.04,2.37))
        xs=[-4.94,-2.88,-1.15,.50,4.14];anim=[]
        def get(t,i):
            d=(i-2)*.16; e=path(t,i); return [.15+d,.15+d,.15+d*.73+e*.19,.15+d*.48+e*.39,.15+e]
        for i in range(5):
            for j in range(4):
                bs=get(0,i); z=line((xs[j],bs[j]),(xs[j+1],bs[j+1]),G,2.45);self.add(z)
                def go(o,t,i=i,j=j):
                    v=get(t,i);o.put_start_and_end_on(p(xs[j],v[j]),p(xs[j+1],v[j+1]))
                anim.append(m.UpdateFromAlphaFunc(z,go,rate_func=m.linear))
        a,ra=meter(4.11,-1.50,3.7);self.add(a,txt("小镜口",4.27,1.13,24,C,True),line((4.16,.40),(4.16,1.0),C,4.8),line((4.16,-.11),(4.16,-.71),C,4.8))
        s.play("a1",m.FadeIn(txt("不同空气 → 折射率不均",-1.05,-1.60,26,V,True)))
        s.play("a2",*anim,ra(lambda t:.12+.78*sum(math.exp(-(path(t,i)/.30)**2) for i in range(5))/5));s.finish()

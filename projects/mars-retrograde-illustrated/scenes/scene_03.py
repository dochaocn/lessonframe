from art import *
class Lesson(m.Scene):
    def construct(self):
        head(self,"连视线，读远处的方向","圆轨道模型 · 相同日期")
        q=shot(self); c=(-3.80,-.02); u=1.15
        self.add(ring(*c,u,A,2),ring(*c,u*1.523679,R,2),sun(*c,.18),card(2.8,.0,5.25,3.60),txt('同一天的观测方向',2.8,1.20,29,W,True))
        self.add(line((.66,-.60),(4.94,-.60),E,2),txt("向左",.85,-.97,21,U),txt("向右",4.76,-.97,21,U))
        def sim(t):
            e,r,a=state(t); xy,zz=pos(c,u,e),pos(c,u,r)
            v=np.asarray(zz)-xy
            end=tuple(np.asarray(xy)+v*(1.09/np.linalg.norm(v)+1))
            return xy,zz,end,a
        e,r,end,a=sim(-75)
        ea=shaded_earth(*e,.145); ma=planet_surface(*r,.125)
        sight=arrow(e,end,V,4)
        skypt=dot(2.8+a*.22,-.6,G,.097); day=badge("模型日 −75",2.8,.50,3.1,G)
        q.play("first",m.FadeIn(ea),m.FadeIn(ma),m.Create(sight),m.FadeIn(skypt),m.FadeIn(day))
        def sweep(start, end):
            def at(_, alpha):
                e,r,en,a=sim(start+(end-start)*alpha)
                ea.move_to(p(*e))
                ma.move_to(p(*r))
                sight.become(arrow(e,en,V,4))
                skypt.move_to(p(2.8+a*.22,-.6))
            label=f"模型日 {start:+d} → {end:+d}"
            return (m.UpdateFromAlphaFunc(sight,at,rate_func=m.linear),
                    m.Transform(day,badge(label,2.8,.50,3.57,G)))
        q.play("pre",*sweep(-75,-36))
        q.play("reverse",*sweep(-36,36))
        q.play("link",m.FadeIn(txt("紫箭头的朝向，决定星空中的角位置",2.8,-1.36,22,V,True,4.94)))
        q.finish()

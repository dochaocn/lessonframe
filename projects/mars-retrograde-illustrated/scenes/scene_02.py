from art import *
class Lesson(m.Scene):
    def construct(self):
        head(self,"地球绕内圈，火星绕外圈","俯视 · 尺寸及时间示意")
        q=shot(self); c=(-2.72,.02); u=1.21
        self.add(sun(*c,.31),card(3.42,.04,4.62,3.61),txt('同一片天空',3.42,1.24,31,W,True))
        inner=ring(*c,u,A,2); outer=ring(*c,u*1.523679,R,2)
        a,b,_=state(-76)
        earth=shaded_earth(*pos(c,u,a),.23); mars=planet_surface(*pos(c,u,b),.19)
        q.play("orbits",m.Create(inner),m.Create(outer),m.FadeIn(earth),m.FadeIn(mars),m.FadeIn(txt('内圈：地球　外圈：火星',3.42,.54,24,A,True,4.05)))
        e1,r1,_=state(0)
        path=lambda kind:polyline([pos(c,u,state(t)[kind]) for t in np.linspace(-76,0,70)],A)
        q.play("catch",m.MoveAlongPath(earth,path(0),rate_func=m.linear),m.MoveAlongPath(mars,path(1),rate_func=m.linear),m.FadeIn(badge("地球在内圈赶上",3.42,-.23,3.76,G)))
        q.play("compare",m.FadeIn(badge("两颗都同向公转",3.42,-.96,3.76,V)))
        q.finish()

from art import *
class Lesson(m.Scene):
    def construct(self):
        head(self,"后退的是视位置，不是公转方向","同向运动的类比")
        q=shot(self)
        self.add(card(0,.03,11.72,3.83),line((-5.46,.06),(5.46,.06),E,3),line((-5.46,-.85),(5.46,-.85),E,3),txt("外侧车",4.57,.88,24,G),txt("内侧观察者",4.28,-1.24,24,A))
        car=lambda x,y,c:m.VGroup(bar(x,y,1.13,.37,c),bar(x-.08,y+.251,.61,.19,c),dot(x-.38,y-.24,'#273951',.13),dot(x+.38,y-.24,'#273951',.13))
        outer=car(-.70,.39,G); inner=car(-3.74,-.53,A)
        self.add(outer,inner)
        q.play("pass",outer.animate.shift(p(1.67,0)),inner.animate.shift(p(6.51,0)))
        q.play("tie",m.FadeIn(badge("观察者更快，外侧车相对落后",0,1.27,5.95,V)))
        q.play("close",m.FadeIn(badge("火星视位置逆行，不是公转反向",-.3,-1.46,6.39,A)))
        q.finish()

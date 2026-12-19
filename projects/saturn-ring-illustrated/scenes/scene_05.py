from art import *
class Lesson(m.Scene):
    def construct(self):
        head(self,"消失的是投影宽度，不是土星环","回看 · 环本身未改变")
        q=shot(self); x=-2.74; y=.02
        back,body,front=world(x,y,1.25,.1)
        self.add(back,body,front,card(3.42,.04,4.92,3.65),txt("侧着看：接近一条线",3.42,1.0,27,W,True,4.6))
        a,b=hemispheres(x,y,1.25,30)
        q.play("open",m.Transform(back,a),m.Transform(front,b),m.FadeIn(badge("转离环面：环重新展开",3.42,.03,4.47,G,24)))
        q.play("resolve",m.FadeIn(badge("环没变，视角变了",3.42,-.91,4.35,A)))
        q.finish()

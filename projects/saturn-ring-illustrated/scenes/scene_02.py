from art import *
class Lesson(m.Scene):
    def construct(self):
        head(self,"只改视角，圆环的短轴就变了","正交投影 · 单一视角变量")
        q=shot(self); x=-2.65; y=.06; r=1.31
        back,body,front=world(x,y,r,42)
        self.add(back,body,front,card(3.51,.06,4.76,3.73),txt('视线离开环面的角度',3.51,1.27,25,W,True,4.22))
        tag=badge("42°",3.51,.62,2.66,G,28); self.add(tag)
        def tip(b):
            f,g=hemispheres(x,y,r,b)
            t=f"{b:g}°" if b>=1 else "接近 0°"
            return [m.Transform(back,f),m.Transform(front,g),m.Transform(tag,badge(t,3.51,.62,2.66,G,28))]
        q.play("tilt",*tip(26))
        q.play("narrow",*tip(10),m.FadeIn(txt('上下的跨度缩小',3.51,-.15,25,A,True)))
        q.play("length",m.FadeIn(txt("左右的跨度几乎不变",3.51,-.79,22,V,True)))
        q.play("edge",*tip(.10))
        q.finish()

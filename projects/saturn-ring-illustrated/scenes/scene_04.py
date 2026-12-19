from art import *
class Lesson(m.Scene):
    def construct(self):
        head(self,"地球在土星环面的哪一边？","示意位置 · 地球并不绕土星")
        q=shot(self)
        sx,sy=-3.61,-.0
        back,body,front=world(sx,sy,.9,0)
        self.add(card(0,0,12.0,3.91),dash((-5.65,0),(5.5,0),E,1.6),back,body,front,txt("环面",-.86,.13,23,U,True))
        ex,ey=3.89,1.29
        earth=shaded_earth(ex,ey,.33); ray=dash((sx+.60,sy+.12),(ex-.30,ey),G,3)
        label=badge("看见环面上方",2.16,1.36,2.78,G,22)
        q.play("above",m.FadeIn(earth),m.Create(ray),m.FadeIn(label))
        q.play("below",earth.animate.move_to(p(ex,-1.18)),m.Transform(ray,dash((sx+.61,sy-.1),(ex-.30,-1.18),V,3)),m.Transform(label,badge("看见环面下方",2.16,1.36,2.78,V,22)))
        q.play("cross",earth.animate.move_to(p(ex,0)),m.Transform(ray,dash((sx+.7,0),(ex-.32,0),A,4)),m.Transform(label,badge("此时几乎侧视",2.16,1.36,2.78,A,22)))
        q.play("note",m.FadeIn(txt("实际时刻取决于地球与土星的位置",1.63,-1.31,25,W,True,6.89)))
        q.finish()

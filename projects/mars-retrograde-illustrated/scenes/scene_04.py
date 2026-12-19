from art import *
class Lesson(m.Scene):
    def construct(self):
        head(self,"把每个日期的角位置连起来","模拟 · 相对背景星 · 非实测")
        q=shot(self)
        self.add(card(0,.01,11.75,3.87),arrow((-5.08,-1.37),(5.28,-1.37),E,2.3),arrow((-5.08,-1.38),(-5.08,1.89),E,2.3),dash((-5.06,.20),(5.06,.20),E,1.3),txt("日期",4.67,-1.63,20,U),txt("角位置", -4.46,1.72,20,U))
        for t in (-70,0,70):
            self.add(txt(str(t),5.05*t/115,-1.65,19,U))
        def segment(a,b,col):
            return polyline([sky(t) for t in np.linspace(a,b,54)],col,4.5)
        q.play("before",m.Create(segment(-115,-36,G)),m.FadeIn(dot(*sky(-36),G,.06)))
        q.play("middle",m.Create(segment(-36,36,A)),m.FadeIn(dot(*sky(36),A,.06)))
        q.play("after",m.Create(segment(36,115,G)))
        q.play("note",m.FadeIn(badge("下降一段 = 逆行",2.41,1.21,3.38,A)))
        q.finish()

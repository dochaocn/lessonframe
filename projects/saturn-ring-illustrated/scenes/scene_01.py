from art import *
class Lesson(m.Scene):
    def construct(self):
        head(self,"为什么土星环有时看起来像一条线？","同一个对象 · 两次观测")
        q=shot(self)
        self.add(card(-3.11,-.04,5.77,3.70),card(3.11,-.04,5.77,3.70))
        self.add(*world(-3.11,.09,1.03,28,-.15),txt("斜着看",-3.11,-1.54,28,G,True))
        blank=world(3.11,.09,1.03,.12)
        q.play("other",*[m.FadeIn(x) for x in blank],m.FadeIn(txt("几乎侧着看",3.11,-1.54,28,A,True)))
        q.play("mark",m.FadeIn(badge("是同一颗土星",0,1.59,3.45,V,22)))
        q.finish()

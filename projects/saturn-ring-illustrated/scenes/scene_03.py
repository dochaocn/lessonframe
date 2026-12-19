from art import *
class Lesson(m.Scene):
    def construct(self):
        head(self,"环带很宽，却很薄","比例需分开看 · 图不同比例")
        q=shot(self)
        self.add(card(-3.2,0,5.65,3.73),card(3.2,0,5.65,3.73),*world(-3.2,.19,.99,27,-.16))
        self.add(txt('许多冰粒和碎屑',-3.2,-1.40,24,U,True))
        # Separate magnified section: the thickness is intentionally exaggerated.
        self.add(txt("主环的侧面（厚度夸张）",3.2,1.23,25,U,True,5))
        q.play("width",m.FadeIn(badge("环带跨度数万千米",-3.2,-.98,4.54,G,23)))
        q.play("height",m.GrowFromCenter(bar(3.20,.37,4.52,.12,'#9F8468')),m.FadeIn(badge("典型厚度约 10 米",3.2,-.34,4.5,A)))
        q.play("compare",m.FadeIn(txt("宽度与厚度不是一个量",3.2,-1.09,24,V,True)))
        q.finish()

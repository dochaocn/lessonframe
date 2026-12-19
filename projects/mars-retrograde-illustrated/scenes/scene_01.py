from art import *
class Lesson(m.Scene):
    def construct(self):
        head(self,"为什么火星有时会在星空中倒着走？","地平线与恒星 · 示意")
        q=shot(self); self.add(cliff())
        planet=planet_surface(-3.91,.48,.31)
        self.add(planet,badge("恒星作参照",4.57,-1.62,2.51,V,22))
        q.play("track",planet.animate.move_to(p(-.33,.67)),m.Create(arrow((-3.53,.22),(-.64,.43),G,5)))
        q.play("back",planet.animate.move_to(p(-1.97,.12)),m.Create(arrow((-.61,.20),(-1.65,-.04),A,5)),m.FadeIn(badge("短暂逆行",-3.68,-1.57,2.46,A,22)))
        q.play("return",planet.animate.move_to(p(1.61,.49)),m.Create(arrow((-1.63,-.27),(1.24,.13),G,5)))
        q.finish()

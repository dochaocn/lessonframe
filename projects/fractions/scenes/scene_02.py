import manimgx as m

from components.classroom import THEME, formula, title, watermark
from components.lesson import Shot, shots
from paper import QUESTION, TOP, BOTTOM, bar, papers, rule


class Compare(m.Scene):
    def construct(self):
        shot = Shot(self, shots()["compare"])
        bases, seams, labels, half, fourth = papers()
        self.add(watermark(), rule(), title(QUESTION), bases, seams, labels, half)
        outline = m.Rectangle(width=2.35, height=.98, color=THEME.primary, stroke_width=3)
        outline.move_to(fourth.get_center())
        self.add(m.DashedVMobject(outline, num_dashes=22), fourth)
        shot.play("overlay", fourth.animate.shift((TOP - BOTTOM)*m.UP).set_fill(THEME.overlap))
        self.add(bar(-3.3, TOP, .035, 1.03, THEME.background))
        lines = m.VGroup(*(m.Line([-3.25+i*.18, TOP-.47, 0], [-2.85+i*.18, TOP+.47, 0],
                                  stroke_width=3, color=THEME.hatch) for i in range(11)))
        result = formula(r"\frac{1}{2} > \frac{1}{4}", color=THEME.accent, size=53)
        result.move_to([0, -1.43, 0])
        shot.play("reveal", m.Succession(m.FadeIn(lines, run_time=.6),
                                         m.FadeIn(result, shift=.12*m.UP, run_time=1.2)))
        shot.finish()

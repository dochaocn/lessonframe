import manimgx as m
from visuals import CYAN, GOLD, ORANGE, Base, curve, cyl, dot, line, tx

from components.lesson import Shot, shots


class Ch02(Base):
    idx = 2
    title = "越过事件视界，光还能出来吗？"

    def construct(self):
        self.setup_ui()
        tracks = shots()
        shot = Shot(self, tracks["rays"])
        hole = cyl(0.55, -0.25, 1.01)
        shot.play(
            "boundary", m.FadeIn(hole), m.FadeIn(tx("事件视界", 0.55, -0.29, 21, CYAN))
        )
        far = line((-5.65, 1.91), (5.75, 1.91), CYAN, 2.8)
        near = curve(
            [(-5.65, 1.00), (-0.1, 1.62), (2.62, 1.56), (5.75, -0.47)], GOLD, 3.5
        )
        caught = curve(
            [(-5.65, -0.82), (-3, -0.82), (-1.5, -0.72), (-0.22, -0.64)], ORANGE, 4.5
        )
        shot.play("far", m.Create(far))
        shot.play("far_label", m.FadeIn(tx("远处：近似直线", -3.42, 2.2, 19, CYAN)))
        shot.play("near", m.Create(near))
        shot.play("near_label", m.FadeIn(tx("近处：发生偏折", 3.75, 1.14, 21, GOLD)))
        shot.play("caught", m.Create(caught))
        shot.play(
            "capture_label",
            m.FadeIn(dot(-0.22, -0.64, ORANGE, 0.09)),
            m.FadeIn(tx("穿过边界：无法逃逸", -3.4, -1.41, 22, ORANGE)),
        )
        shot.play("highlight", hole.animate.set_stroke(color=GOLD))
        shot.finish()

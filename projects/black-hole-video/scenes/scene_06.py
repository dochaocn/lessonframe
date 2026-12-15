import manimgx as m
from visuals import CYAN, GOLD, Base, disk, p, tx

from components.lesson import Shot, shots


class Ch06(Base):
    idx = 6
    title = "为什么一侧更亮？"

    def construct(self):
        self.setup_ui()
        tracks = shots()
        shot = Shot(self, tracks["motion"])
        d = disk(0.51).move_to(p(0, 0.27))
        shot.play("disk", m.FadeIn(d))
        a = m.Arrow(p(3.42, 0.91), p(3.42, -0.62), buff=0, color=GOLD, stroke_width=4)
        b = m.Arrow(p(-3.42, -0.62), p(-3.42, 0.91), buff=0, color=CYAN, stroke_width=4)
        shot.play(
            "arrows",
            m.FadeIn(a),
            m.FadeIn(b),
            m.FadeIn(tx("朝向我们", 4.83, 0.2, 23, GOLD)),
            m.FadeIn(tx("远离我们", -4.83, 0.2, 23, CYAN)),
            m.FadeIn(tx("观察者", 0, -2.26, 20, CYAN)),
        )
        shot.play("boost", m.FadeOut(d), m.FadeIn(disk(0.51, True).move_to(p(0, 0.27))))
        shot.play("label", m.FadeIn(tx("相对论性多普勒增亮", 0, -1.65, 27, GOLD)))
        shot.finish()

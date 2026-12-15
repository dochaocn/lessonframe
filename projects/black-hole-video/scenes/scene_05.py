import math

import manimgx as m
from visuals import (
    CYAN,
    GOLD,
    MUTED,
    ORANGE,
    Base,
    curve,
    cyl,
    disk,
    dot,
    line,
    orbit,
    p,
    tx,
)

from components.lesson import Shot, shots


def frame_ray(x):
    hole = cyl(x, 0.28, 0.63, "#846277")
    disk = m.VGroup(
        orbit(x, 0.28, 1.73, 0.155, 0, math.tau, "#B65C37", 2.5),
        orbit(x, 0.28, 1.43, 0.155, 0, math.tau, "#D77F4D", 1.8),
    )
    source = dot(x - 2.12, 0.28, ORANGE, 0.085)
    camera = dot(x + 2.40, 0.28, CYAN, 0.085)
    return m.VGroup(
        disk,
        hole,
        source,
        camera,
        tx("背侧光源", x - 2.04, -0.89, 17, ORANGE),
        tx("观察者", x + 2.27, -0.89, 17, CYAN),
    )


class Ch05(Base):
    idx = 5
    title = "为什么能看见吸积盘背面？"

    def construct(self):
        self.setup_ui()
        tracks = shots()
        shot = Shot(self, tracks["compare"])
        self.add(
            line((0, 2.34), (0, -2.32), "#425370", 1.6),
            tx("不考虑偏折", -3.53, 2.08, 24, MUTED),
            tx("考虑引力透镜", 3.43, 2.08, 24, GOLD),
        )
        right_panel = frame_ray(3.45)
        shot.play("panels", m.FadeIn(frame_ray(-3.48)), m.FadeIn(right_panel))
        a = line((-5.6, 0.28), (-4.115, 0.28), ORANGE, 3.6)
        shot.play("straight", m.Create(a))
        shot.play("blocked", m.FadeIn(tx("被挡住", -3.5, -1.63, 24, ORANGE)))
        up = curve(
            [(1.33, 0.28), (2.17, 1.75), (3.65, 2.16), (4.98, 1.20), (5.85, 0.28)],
            GOLD,
            3.55,
        )
        dn = curve(
            [(1.33, 0.28), (2.16, -1.35), (3.68, -1.72), (5.03, -0.94), (5.85, 0.28)],
            "#FCAA55",
            3.1,
        )
        shot.play("upper", m.Create(up))
        shot.play("lower", m.Create(dn))
        arrival = m.VGroup(
            m.Circle(radius=0.20, color=CYAN, stroke_width=2).move_to(p(5.85, 0.28)),
            tx("绕过黑洞，抵达观察者", 3.62, -2.03, 22, GOLD),
        )
        shot.play("arrival", m.FadeIn(arrival))
        shot.finish()
        shot = Shot(self, tracks["image"])
        image = disk(0.26).scale(0.90).move_to(p(3.44, 0.23))
        arcs = m.VGroup(
            *[
                curve(
                    [(3.44 - j, 0.26), (2.09, 1.85), (4.79, 1.85), (3.44 + j, 0.26)],
                    color,
                    2.6,
                )
                for j, color in [(1.4, ORANGE), (1.31, GOLD), (1.23, "#E77F46")]
            ],
            curve(
                [(1.98, 0.26), (2.61, -1.05), (4.28, -1.05), (4.91, 0.26)], ORANGE, 3
            ),
        )
        shot.play(
            "image",
            *[m.FadeOut(o) for o in (right_panel, arrival, up, dn)],
            m.FadeIn(image),
            m.Create(arcs),
        )
        shot.play("label", m.FadeIn(tx("观察者看到的透镜像", 3.45, -1.45, 20, ORANGE)))
        shot.finish()

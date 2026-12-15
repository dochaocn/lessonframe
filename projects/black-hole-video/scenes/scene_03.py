import math

import manimgx as m
from visuals import (
    GOLD,
    ORANGE,
    Base,
    disk,
    orbit,
    p,
    path_piece,
    tx,
)

from components.lesson import Shot, shots


class Ch03(Base):
    idx = 3
    title = "是谁点亮了光环？"

    def construct(self):
        self.setup_ui()
        tracks = shots()
        shot = Shot(self, tracks["flow"])
        sun = disk(0.68).scale(1.0).move_to(p(0, 0.17))
        shot.play("disk", m.FadeIn(sun))
        shot.play("tilt", m.Transform(sun, disk(0.29).move_to(p(0, 0.03))))
        shot.play(
            "flow", m.FadeIn(self.mark("吸积流", (-4.92, 0.93), (-1.85, 0.31), GOLD))
        )
        track = orbit(0, 0.05, 2.37, 0.32, 0, math.tau, GOLD, 1.6)
        particles = [path_piece(track, (a + 0.1) / 4) for a in range(4)]
        self.add(*particles)
        shot.play(
            "particles",
            *[
                m.MoveAlongPath(
                    q,
                    orbit(
                        0,
                        0.05,
                        2.37,
                        0.32,
                        (a + 0.1) * math.tau / 4,
                        (a + 0.1) * math.tau / 4 + math.tau,
                        GOLD,
                        1.6,
                    ),
                    rate_func=m.linear,
                )
                for a, q in enumerate(particles)
            ],
        )
        shot.play(
            "gas",
            m.FadeIn(self.mark("高温气体和磁场", (4.73, 0.93), (1.85, 0.36), ORANGE)),
        )
        shot.play(
            "conclusion",
            m.FadeIn(tx("发光的是周围物质，不是黑洞内部", 0, -1.82, 25, GOLD)),
        )
        shot.finish()

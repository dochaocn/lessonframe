import math

import manimgx as m
import numpy as np
from visuals import (
    CYAN,
    GOLD,
    MUTED,
    Base,
    curve,
    cyl,
    dot,
    p,
    tx,
)

from components.lesson import Shot, shots


def grid(deform):
    def f(x, y):
        r2 = ((x + 0.28) / 2.4) ** 2 + ((y + 0.02) / 1.3) ** 2
        return p(x, y - deform * 1.18 * math.exp(-r2))

    lines = m.VGroup()
    for y in np.linspace(-0.87, 1.67, 9):
        o = m.VMobject(color="#376B9B", stroke_width=1.16)
        o.set_points_as_corners([f(x, y) for x in np.linspace(-5.95, 5.95, 55)])
        lines.add(o)
    for x in np.linspace(-5.95, 5.95, 17):
        o = m.VMobject(color="#376B9B", stroke_width=1.15)
        o.set_points_as_corners([f(x, y) for y in np.linspace(-0.87, 1.67, 35)])
        lines.add(o)
    return lines


class Ch04(Base):
    idx = 4
    title = "引力改变光走的路线"

    def construct(self):
        self.setup_ui()
        tracks = shots()
        shot = Shot(self, tracks["grid"])
        g = grid(0)
        shot.play("grid", m.FadeIn(g))
        path = curve([(-5.70, 1.21), (-1, 1.21), (1, 1.21), (5.70, 1.21)])
        shot.play("straight", m.Create(path))
        caption = tx("弱引力区：光近似直行", 0, -1.90, 23)
        shot.play("weak", m.FadeIn(caption))
        bent = curve(
            [(-5.70, 1.21), (-2.0, 1.45), (-0.65, 1.37), (1.65, 0.84), (5.70, 0.06)]
        )
        shot.play(
            "bend", m.Transform(g, grid(1)), m.Transform(path, bent), m.FadeOut(caption)
        )
        shot.play(
            "analogy",
            m.FadeIn(cyl(-0.15, -0.58, 0.41, CYAN)),
            m.FadeIn(tx("网格是教学比喻，不是实体", 0, -2.25, 18, MUTED)),
        )
        shot.play("trace", m.MoveAlongPath(dot(-5.7, 1.21), bent, rate_func=m.linear))
        shot.play("lens", m.FadeIn(tx("引力透镜", 0, -1.86, 24, GOLD)))
        shot.finish()

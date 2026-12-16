import json
import os

import manimgx as m

from components.classroom import THEME, formula, text, title, watermark
from components.lesson import Shot, shots
from components.physics import force_arrow


class Balance(m.Scene):
    def construct(self):
        shot = Shot(self, shots()["balance"])
        params = json.loads(os.environ["VIDEO_PARAMETERS"])
        g, t = params["weight_n"], params["tension_n"]
        scale = .34
        y = .94
        self.add(watermark(), title("静止时，三力平衡"),
                 text("力的方向与大小", color=THEME.muted, size=THEME.label).shift(3.52 * m.UP),
                 m.Line([-3.02, y, 0], [3.02, y, 0], color=THEME.line, stroke_width=3))
        gravity = force_arrow([-2, y, 0], m.DOWN, g, scale, f"重力 G  {g} N", color=THEME.ink)
        tension = force_arrow([0, y, 0], m.UP, t, scale, f"拉力 T  {t} N")
        buoyancy = force_arrow([2, y, 0], m.UP, g-t, scale, "浮力 F", color=THEME.accent)
        shot.play("forces", m.LaggedStart(*(m.FadeIn(a) for a in (gravity, tension, buoyancy)),
                                          lag_ratio=.34))
        relation = formula(r"T + F = G \quad\Rightarrow\quad F = G - T", size=41).shift(1.98 * m.DOWN)
        answer = formula(rf"F = {g}\,\mathrm{{N}} - {t}\,\mathrm{{N}} = {g-t}\,\mathrm{{N}}",
                         color=THEME.accent).shift(2.69 * m.DOWN)
        shot.play("relation", m.FadeIn(relation))
        shot.play("result", m.FadeIn(answer))
        shot.finish()

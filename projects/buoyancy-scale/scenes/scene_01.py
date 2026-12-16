import json
import os

import manimgx as m

from components.classroom import THEME, ask_and_hold, change_reading, text, title, watermark
from components.lesson import Shot, shots
from components.physics import force_meter, tank


class Measure(m.Scene):
    def construct(self):
        tracks = shots()
        shot = Shot(self, tracks["measure"])
        params = json.loads(os.environ["VIDEO_PARAMETERS"])
        weight, tension = params["weight_n"], params["tension_n"]
        heading = title("观察测力计的示数")
        meter = force_meter(weight).shift(2.65 * m.UP)
        reference = text(f"空气中  {weight} N", size=THEME.label, color=THEME.muted)
        reference.move_to([-2.05, 1.36, 0])
        edge, center = 1.1, -.30
        cube = m.Square(side_length=edge, stroke_width=3, color=THEME.accent,
                        fill_color="#B26E25", fill_opacity=1).shift(center*m.UP)
        wire = m.Line(meter.get_bottom(), cube.get_top(), color=THEME.ink, stroke_width=3)
        mount = m.Line([-1.6, 3.58, 0], [1.6, 3.58, 0], color=THEME.muted)
        link = m.Line(mount.get_center(), meter.get_top(), color=THEME.muted)
        start, lift = -1.14, 1.68
        water = tank(5.55, 1.68).shift(start * m.UP)

        def value_at(t):
            submerged = (start + lift*t - (center - edge/2)) / edge
            return weight - (weight - tension) * min(1, max(0, submerged))

        self.add(watermark(), heading, mount, link, wire, meter, reference, cube, water)
        shot.play("immerse", water.animate.shift(lift * m.UP), change_reading(meter[1], value_at))
        ask_and_hold(shot, heading, "浮力有多大？", tracks["think"])

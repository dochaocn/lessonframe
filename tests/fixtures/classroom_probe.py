"""由 manimgx inspect 执行的方形画幅与组件几何测试。"""
import manimgx as m

from components.classroom import change_reading, formula, reading, title
from components.physics import force_arrow

m.config.pixel_width = m.config.pixel_height = 1080


class Probe(m.Scene):
    def construct(self):
        heading = title("观察测力计的示数")
        try:
            title("演示很长的标题" * 6)
        except ValueError:
            pass
        else:
            raise AssertionError("应拒绝超宽标题")

        for direction in (m.UP, m.DOWN, m.LEFT, 3*m.RIGHT, m.UP + m.LEFT):
            for value in (6, 4, 2):
                arrow = force_arrow([0, 0, 0], direction, value, .34, "测试")[0]
                assert abs(arrow.get_length() - value * .34) < 1e-6
                assert (arrow.get_end() - arrow.get_start()) @ direction > 0

        meter = reading(9, "N").shift(.3*m.RIGHT)
        edge = meter[0].get_right().copy()
        suffix = meter[1].get_center().copy()
        self.add(heading, meter)
        self.play(change_reading(meter, lambda t: 9 + 3*t), run_time=.5)
        assert abs(meter[0].get_right()[0] - edge[0]) < 1e-6
        assert (meter[1].get_center() == suffix).all()
        assert meter[0].get_value() == 12
        self.add(formula("T = 12\\,\\mathrm{N}").shift(m.DOWN*1.45))
        self.wait(.1)

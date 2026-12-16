"""在与课程相同的渲染环境检查组件几何和图鉴工厂。"""

import math

import manimgx as m
import numpy as np

from components.astronomy import earth, launch, stars
from components.buoyancy import displacement
from components.cabin import astronaut
from components.classroom import watermark
from components.curves import bezier, dashed_path, parametric
from components.fractions import strip
from components.optics import rainbow, ray
from scripts.component_samples import SAMPLES


class LibraryProbe(m.Scene):
    def construct(self):
        for name, factory in SAMPLES.items():
            sample = factory()
            assert 0 < sample.width < math.inf and 0 < sample.height < math.inf, name

        points = bezier([(0, 0), (1, 2), (2, 0)], 3)
        assert np.allclose(points, [[0, 0], [1, 1], [2, 0]])
        assert np.allclose(parametric(lambda t: (t, 2 * t)).get_end(), [1, 2, 0])
        dashed = dashed_path(lambda t: (t, 0), n=4, fraction=0.5)
        assert len(dashed) == 4 and np.allclose(dashed[-1].get_end(), [0.875, 0, 0])

        # 同一函数多次调用不能共享已变换的图形。
        globe = earth(0, 0, 1)
        globe.shift(m.LEFT)
        assert np.allclose(earth(0, 0, 1).get_center(), m.ORIGIN)
        assert np.allclose(stars()[0].get_center(), stars()[0].get_center())
        for speed in (0.7, 0.9, 0.99, 1):
            path, end = launch(0, 0, 1, 1.3, speed, "#FFFFFF")
            assert np.allclose(path.get_start(), [0, 1.3, 0])
            assert np.allclose(path.get_end()[:2], end)
            if speed < 0.95:
                assert np.isclose(np.linalg.norm(end), 1)
            else:
                assert np.allclose(end, [0, 1.3])

        _, arm, pivot = astronaut()
        distance = np.linalg.norm(arm[0].get_center() - pivot)
        arm.rotate(0.5, about_point=pivot)
        assert np.isclose(np.linalg.norm(arm[0].get_center() - pivot), distance)

        base, seams, fill = strip(0, 0, 5, 2, width=10)
        assert len(seams) == 4 and np.isclose(fill.width, 4)
        assert np.isclose(base.get_left()[0], fill.get_left()[0])
        assert len(rainbow(0, 0, 1, horizon=2)) == 0
        for vector in ray(1.333):
            assert np.isclose(np.linalg.norm(vector), 1)
        for fn, args in [
            (bezier, ([(0, 0)],)),
            (dashed_path, (lambda t: (t, 0), 0)),
            (strip, (0, 0, 0)),
            (strip, (0, 0, 2, 3)),
            (displacement, (0, 0, 1)),
            (ray, (1,)),
            (rainbow, (0, 0, 0.01)),
            (launch, (0, 0, 1, 2, 1.1, "#FFFFFF")),
        ]:
            try:
                fn(*args)
            except ValueError:
                continue
            raise AssertionError(f"{fn.__name__} 接受了越界参数 {args}")
        self.add(watermark(), globe)
        self.wait(0.1)

"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import cos, pi, sin
from random import Random

from components.sky_pair import A, G, L, SkyPair, V, W


def diagram(k):
    labels = [
        ["追溯光的来源", "早期高温气体"],
        ["频繁散射", "原方向被打乱"],
        ["电子尚未结合", "自由电子减少"],
        ["最后一次散射", "各方向的来光"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    if k < 4:
        for j, side in enumerate([a, b]):
            rng = Random(32)
            for h in range(5 if k == 3 and j else 50):
                side.dot(rng.uniform(-2.3, 2.3), rng.uniform(-1, 1), 0, L, 0.042)
            if k == 3 and j:
                points = [(-2.24, 0), (1.36, 0.56), (2.3, -0.66)]
            else:
                points = [
                    (-2.24 + 4.48 * i / 16, rng.uniform(-0.85, 0.85)) for i in range(17)
                ]
            side.path(points, 1 + j, [A, G][j], True)
            side.ring(*points[-1], 0.14, 3, W)
    else:
        a.path(
            [(-2, 0), (-1.6, 0.72), (-1.41, -0.61), (-0.81, 0.45), (2.21, 0)],
            1,
            G,
            True,
        )
        a.ring(-0.81, 0.45, 0.19, 2, W)
        b.body("earth", 0, 0, 0.21)
        b.ring(0, 0, 1.04, 2, V)
        for i in range(8):
            t = i * pi / 4
            b.path([(cos(t), sin(t)), (0.23 * cos(t), 0.23 * sin(t))], 3, A, True)
    return pair

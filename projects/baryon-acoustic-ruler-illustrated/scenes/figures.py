"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import exp
from random import Random

from components.sky_pair import A, G, L, R, SkyPair, V, W


def diagram(k):
    labels = [
        ["星系的位置", "星系对的距离"],
        ["中心的密度峰", "声波球壳"],
        ["重叠的扰动", "大量星系对的统计"],
        ["同体积的随机目录", "相对配对超额"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    rng = Random(39)
    for j in range(53):
        a.dot(
            rng.uniform(-2.15, 2.15),
            rng.uniform(-0.95, 0.95),
            0,
            L if k == 4 else W,
            0.032,
        )
    a.body("galaxy", 0, 0, 0.21, 1)
    for j in range(3 if k == 3 else 1):
        a.ring([0, -1.09, 1.07][j], 0, 0.96, 2, [A, V, R][j])
    if k == 2:
        b.dot(0, 0, 1, W)
        for i in range(3):
            b.ring(0, 0, 0.33 * (i + 1), 1 + i, A)
    else:
        b.axis()
        b.graph(lambda t: -0.62 + 0.3 * exp(-6 * t), 1, V)
        b.graph(
            lambda t: (
                -0.62 + 0.3 * exp(-6 * t) + 0.94 * exp(-(((t - 0.68) / 0.062) ** 2))
            ),
            2,
            A,
        )
        b.tag("约 5 亿光年" if k < 4 else "102 对比 100", 0.58, 0.79, 3, G)
    return pair

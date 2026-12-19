"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import cos, pi, sin

from components.sky_pair import A, G, SkyPair, V, W


def diagram(k):
    labels = [
        ["背景超新星", "十字排列的四个像"],
        ["同一次爆发", "不同路径的到达时差"],
        ["拟合前景质量", "预测另一幅像"],
        ["2014 年的像", "2015 年再现"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    if k in [1, 4]:
        a.body("galaxy", 0, 0, 1.2)
        if k == 1:
            a.body("star", 0.66, 0.37, 0.18, 1, G)
        b.body("galaxy", 0, 0, 0.91)
        for j in range(4):
            t = pi * j / 2
            (b if k == 1 else a).body(
                "star", 1.03 * cos(t), 0.77 * sin(t), 0.083, 1 + j % 2, G
            )
        if k == 4:
            b.body("star", 1.87, 0.57, 0.14, 2, G)
        b.ring(1.87 if k == 4 else 1.03, 0.57 if k == 4 else 0, 0.25, 3, W)
    elif k == 3:
        a.body("galaxy", 0, 0, 0.76)
        for i in range(5):
            a.oval(0, 0, 1.61, 0.92, 1, A, start=1.25 * i, span=0.59)
            b.oval(0, 0, 1.61, 0.92, 2, G, start=1.25 * i, span=0.59)
        b.body("galaxy", 0, 0, 0.76)
        b.ring(1.87, 0.57, 0.28, 3, W)
    else:
        a.body("star", -2.27, 0, 0.105, 0, G)
        a.body("galaxy", 0, 0, 0.62)
        for i, h in enumerate([0.58, -0.86, 1.04]):
            a.path(
                [(-2.27, 0), (-0.44, h), (0.36, h), (2.22, 0)],
                i + 1,
                [V, A, G][i],
                True,
            )
            b.path(
                [
                    (-2.2, 0.63 - i * 0.63),
                    (-1.62 + [0, 2, 7][i] * 0.52, 0.63 - i * 0.63),
                ],
                i + 1,
                [V, A, G][i],
                True,
            )
            b.dot(-1.62 + [0, 2, 7][i] * 0.52, 0.63 - i * 0.63, i + 1, G)
    return pair

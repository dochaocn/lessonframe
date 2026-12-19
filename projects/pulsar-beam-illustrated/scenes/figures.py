"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import exp

from components.sky_pair import BLUE, A, G, SkyPair, V, W


def diagram(k):
    labels = [
        ["接收方向", "脉冲节拍 · 模拟音"],
        ["自转轴和磁轴", "波束扫过视线"],
        ["灯塔模型", "四个峰，三个间隔"],
        ["错过波束", "双峰的可能性"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    a.body("star", 0, 0, 0.38, 0, BLUE)
    a.dash((0, -1.09), (0, 1.09), 0, W)
    a.path([(-1.76, -0.75), (1.76, 0.75)], 0 if k == 1 else 1, G)
    for y in [-0.77, 0.77]:
        a.oval(0, y, 1.78, 0.29, 2, A, marker=True)
    a.vector((1.7, 0.74), (2.39, 0.96 if k != 4 else -0.3), 3, V)
    b.axis()
    # 一个周期 50 个采样点，四峰位于 1/8、3/8、5/8、7/8。
    b.path(
        [
            (
                -2.25 + 4.5 * i / 200,
                -0.76
                + 1.59 * exp(-(((i / 50 - 0.5 - round(i / 50 - 0.5)) / 0.114) ** 2)),
            )
            for i in range(201)
        ],
        1,
        A,
        True,
    )
    if k == 4:
        b.graph(
            lambda t: -0.75 + 0.91 * exp(-(((t * 4 - round(t * 4)) / 0.11) ** 2)), 2, G
        )
    else:
        b.vector((-1.687, 0.96), (1.687, 0.96), 2)
    b.tag("2.4 秒" if k == 3 else "时间 →", 1.37, -1.1, 3)
    return pair

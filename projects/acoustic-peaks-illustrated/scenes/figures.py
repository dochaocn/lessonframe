"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import cos, exp, pi, sin, tau

from components.sky_pair import BLUE, A, G, R, SkyPair, V, W


def diagram(k):
    labels = [
        ["放大的温度起伏", "角尺度上的起伏强度"],
        ["引力和光压", "压缩与稀疏交替"],
        ["三种振动节拍", "同一时刻定格"],
        ["振动的极值", "简化的声学峰"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    if k == 1:
        for i in range(16):
            for j in range(7):
                u = sin(0.91 * i) + cos(2 * j + 0.43 * i) + sin(1.35 * i - 0.69 * j)
                a.dot(
                    -2.12 + i * 0.28,
                    -0.87 + j * 0.29,
                    1,
                    BLUE if u < 0 else R,
                    0.055 + 0.029 * abs(u),
                )
    else:
        for j in range(3):
            a.graph(
                lambda t, j=j: (
                    0.69 * (1 - j)
                    + 0.24 * cos(pi * ([1, 1.5, 2][j] if k == 3 else j + 1) * t)
                ),
                j + 1,
                [A, V, G][j],
            )
        a.dash((2.25, -1.06), (2.25, 1.06), 2, W)
    b.axis()
    if k == 2:
        b.graph(lambda t: 0.71 * cos(tau * 2 * t), 2, G)
    else:
        b.graph(lambda t: -0.87 + 1.7 * cos(4 * pi * t) ** 2 * exp(-0.7 * t), 2, A)
    for j in range(1, 4):
        b.dot(
            -2.25 + 1.125 * j,
            (0.71 if j % 2 == 0 else -0.71)
            if k == 2
            else -0.87 + 1.7 * exp(-0.175 * j),
            3,
            G,
        )
    return pair

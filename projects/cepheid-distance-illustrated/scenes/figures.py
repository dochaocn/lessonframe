"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import cos, pi, sin

from components.sky_pair import A, G, SkyPair, V


def diagram(k):
    labels = [
        ["亮度起伏", "脉动周期"],
        ["近邻变星", "周光关系"],
        ["远处的变星", "从周期读光度"],
        ["相同的光度", "收到的光随距离减弱"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    if k < 4:
        a.body("sun", 0, 0, 0.75)
        for j in range(2):
            a.ring(0, 0, 0.93 + 0.14 * j, j + 1, [G, A][j])
        b.axis()
        if k == 1:
            b.graph(lambda t: 0.62 * cos(4 * pi * t) - 0.17 * sin(8 * pi * t), 1, A)
            b.vector((-2.22, 0.94), (0.03, 0.94), 3, G)
        else:
            b.graph(lambda t: -0.75 + 1.53 * t, 1, V)
            for j in range(6):
                b.dot(-2.25 + 0.9 * j, -0.75 + 0.306 * j, 2, A)
            b.path([(0.9, -0.9), (0.9, 0.321), (-2.25, 0.321)], 3, G)
    else:
        a.body("star", -2, 0, 0.23, 0, G)
        for i in range(2):
            x = -2 + 1.31 * (1 + 2 * i)
            a.path([(-2, 0), (x, 0.35 + 0.65 * i)], i + 1, [A, V][i])
            a.path([(-2, 0), (x, -0.35 - 0.65 * i)], i + 1, [A, V][i])
        b.axis()
        b.graph(lambda t: -0.85 + 1.68 / (1 + 2 * t) ** 2, 2, A)
        b.tag("3 倍远 → 1/9 亮", 0.56, 0.74, 3, G)
    return pair

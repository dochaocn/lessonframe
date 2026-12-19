"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import sin

from components.sky_pair import A, G, SkyPair, V


def diagram(k):
    labels = [
        ["近处与远方的爆发", "红移与光度距离"],
        ["近处校准", "减速模型"],
        ["同一红移", "光度距离与红移"],
        ["多次独立爆发", "实测趋势示意"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    for j in range(2):
        x = -1.16 + 2.32 * j
        a.body("galaxy", x, 0, 0.93 - 0.33 * j)
        a.body("star", x + 0.36, 0.27, 0.15 - 0.071 * j, j + 1, G)
    b.axis()
    b.graph(lambda t: -0.82 + 1.32 * t, 1, V)
    if k >= 3:
        b.graph(lambda t: -0.82 + 1.32 * t + 0.19 * t * t, 2, A)
    if k != 4:
        b.dash((1.24, -0.86), (1.24, 0.91), 2)
    for j in range(1, 11):
        t = j / 10
        y = -0.82 + 1.32 * t + (0.19 * t * t + 0.054 * sin(24 * t) if k >= 3 else 0)
        if k != 2 or t < 0.4:
            b.dot(-2.25 + 4.5 * t, y, 3, G, 0.056)
    return pair

"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import cos, sin, sqrt, tau
from random import Random

from components.sky_pair import A, G, L, SkyPair, V


def diagram(k):
    labels = [
        ["星云的外轮廓", "半径缩小，中心升温"],
        ["向内压缩", "引力释放的能量"],
        ["能量从哪里来", "十份能量的分配"],
        ["气体云前后对比", "总能量变化"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    rng = Random(110)
    for j in range(95):
        t = tau * rng.random()
        r = sqrt(rng.random())
        a.dot(1.85 * r * cos(t), 0.99 * r * sin(t), 0, L, 0.023)
        a.dot(0.89 * r * cos(t), 0.53 * r * sin(t), 1, A, 0.027)
    a.body("sun", 0, 0, 0.29, 2)
    for side in [-1, 1]:
        a.vector((side * 2.25, 0), (side * 1, 0), 1, G)
    if k == 1:
        b.axis()
        b.graph(lambda t: 0.75 - 1.1 * t, 2, A)
        b.graph(lambda t: -0.7 + 1.2 * t, 3, G)
        b.tag("温度", 1.48, 0.86, 3, G)
    else:
        b.axis(0)
        for j, (h, t) in enumerate(
            [
                (-0.82, "势能"),
                (0.41, "热运动"),
                (0.41 if k != 4 else -0.41, "辐射" if k != 4 else "总能量"),
            ]
        ):
            x = (j - 1) * 1.6
            b.bar(x, h, j + 1, [V, G, A][j], 0.74, 0)
            b.tag(t, x, 0.35 if h < 0 else -0.35, j + 1)
    return pair

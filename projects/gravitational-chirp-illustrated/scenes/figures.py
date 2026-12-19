"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import cos, exp, pi, sin, tau

from components.sky_pair import A, G, SkyPair, V


def diagram(k):
    labels = [
        ["双黑洞绕行", "波峰越来越密 · 模拟音"],
        ["半圈后位置互换", "一圈对应两个波峰"],
        ["间距逐渐缩小", "轨道频率上升"],
        ["最后几圈", "并合与余振"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    for j in range(2):

        def pos(t, j=j):
            r = 1.75 if k == 2 else 1.87 - (1.61 if k == 4 else 1.06) * t
            z = pi * j + (pi if k == 2 else 4 * pi) * t
            return r * cos(z), 0.5 * r * sin(z)

        a.path([pos(t / 200) for t in range(201)], 1, [A, V][j], True)
        a.body("hole", *pos(1), 0.17 if k == 4 else 0.23, 2)
    b.axis(0)
    if k == 2:
        b.graph(lambda t: 0.72 * cos(4 * pi * t), 2, G)
    elif k == 3:
        b.graph(lambda t: -0.62 + 0.48 * ((1 - 0.5 * t) ** (-1.5) - 1), 2, G)
    else:
        b.graph(
            lambda t: (
                (0.19 + 0.78 * t)
                * sin(tau * (2 * t + 9 * t**3))
                * exp(-max(0, t - 0.8) * (21 if k == 4 else 0))
            ),
            1 if k == 1 else 2,
            G,
        )
    b.tag(["时间 →", "两个波峰", "约 2.8 倍", "振幅衰减"][k - 1], -1.02, 0.98, 3)
    return pair

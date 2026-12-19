"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import cos, pi, tau

from components.sky_pair import BLUE, A, G, R, SkyPair, W


def diagram(k):
    labels = [
        ["同一颗星的暗线", "视向速度随时间变化"],
        ["第四、八、十二天", "波峰间隔"],
        ["围绕共同质心", "一圈的速度投影"],
        ["行星与星斑", "对照另一次观测"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    if k <= 2:
        for j in range(3):
            a.body(
                "spectrum",
                0,
                0.67 - j * 0.67,
                2.24,
                j + 1,
                h=0.4,
                lines=[
                    n * (1 + 0.03 * (j - 1 if k == 1 else 1)) for n in (440, 500, 600)
                ],
            )
        a.dash((-0.747, -1), (-0.747, 1))
    else:
        a.body("sun", -0.45, 0, 0.38, 0, spot=k == 4)
        a.oval(0, 0, 0.45, 0.28, 1, A, marker=True, start=pi)
        a.dot(0, 0, 1, W)
        a.oval(0, 0, 2.05, 0.92, 2, G, marker=True)
        a.body("planet", 2.05, 0, 0.15, 2, kind="jupiter")
    b.axis(0)
    if k == 1:
        b.graph(lambda t: -0.71 * cos(pi * t), 1, A)
        for i in range(3):
            b.dot(2.25 * (i - 1), 0.71 * (i - 1), i + 1, [BLUE, W, R][i])
    elif k == 3:
        b.graph(lambda t: 0.71 * cos(tau * t), 1, A)
        b.dot(-2.25, 0.71, 2)
        b.dot(2.25, 0.71, 3)
        b.vector((-2.25, 0.99), (2.25, 0.99), 3)
    else:
        b.graph(lambda t: 0.71 * cos(6 * pi * t), 1, A)
    if k == 4:
        b.graph(lambda t: 0.71 * cos(6 * pi * t + 0.9 * t), 2, R)
        b.tag("相位是否稳定？", 0, -1, 3)
    elif k == 2:
        for j in range(1, 4):
            x = -2.25 + 1.5 * j
            b.dot(x, 0.71, 2)
            b.tag(str(4 * j), x, -0.98, 2)
        b.vector((-0.75, 0.99), (0.75, 0.99), 3)
    return pair

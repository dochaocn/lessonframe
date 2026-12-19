"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import pi, sin

from components.sky_pair import A, G, SkyPair


def diagram(k):
    labels = [
        ["相同大小的恒星", "相同的凌日深度"],
        ["横穿与擦边", "进出所用时间"],
        ["同周期的两颗行星", "两组视向速度"],
        ["相同体积", "质量与平均密度之比"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    if k == 4:
        for j in range(2):
            x = -1.1 + 2.2 * j
            a.body("planet", x, 0, 0.76, j, kind=["uranus", "mars"][j])
            a.tag("甲乙"[j], x, -1, 1)
            b.bar(x, 0.77 * (j + 1), j + 1, [A, G][j], 0.87)
        b.tag("1 ∶ 2", 0, 0.98, 3)
    else:
        a.body("sun", 0, 0, 0.96)
        for j in range(2):
            y = 0.91 * j if k == 2 else 0
            a.path([(-2.3, y), (2.3, y)], j + 1, [A, G][j], True)
            a.dot(0.36 * j if k != 2 else 0, y, j + 1, "#152443", 0.096)
        b.axis(0 if k == 3 else -0.9)
        for j in range(2):
            if k == 3:
                b.graph(
                    lambda t, j=j: 0.42 * (1 + j) * sin(4 * pi * t), j + 2, [A, G][j]
                )
            else:
                b.graph(
                    lambda t, j=j: (
                        0.62
                        - (1.12 - 0.63 * j * (k == 2))
                        * max(
                            0, min(1, (0.29 - abs(t - 0.5) - 0.14 * j * (k == 2)) * 12)
                        )
                    ),
                    j + 2,
                    [A, G][j],
                    w=4 - j * 2,
                )
    return pair

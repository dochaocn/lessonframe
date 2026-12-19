"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import exp, sqrt

from components.sky_pair import BLUE, A, G, L, R, SkyPair, V, W


def diagram(k):
    labels = [
        ["氢气与星系盘", "中性氢的射电谱线"],
        ["发光物质分布", "预计圆周速度"],
        ["逐圈取样", "速度对半径"],
        ["延展的暗晕", "包围质量对半径"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    a.body("galaxy", 0, 0, 1.63, inclination=0.51, rotation=0)
    for j in range(3):
        a.oval(0, 0, 1.3 + 0.5 * j, 0.56 + 0.22 * j, j + 1, [L, A, G][j])
    if k == 1:
        # 同一条 21 厘米发射线，横轴为相对静止波长的偏移，纵轴为强度。
        b.axis()
        for j in range(2):
            b.graph(
                lambda t, j=j: (
                    -0.86 + 1.32 * exp(-(((t - 0.35 - 0.3 * j) / 0.066) ** 2))
                ),
                1 + j,
                [BLUE, R][j],
            )
        b.tag("21 厘米", 0, 0.98, 3, W)
        b.tag("波长 →", 1.69, -0.63, 3, G)
        b.dash((0, -0.92), (0, 0.92), 3, W)
    else:
        b.axis()

        def speed(t):
            return -0.85 + 1.55 * (t * 4 if t < 0.25 else sqrt(0.25 / t))

        b.graph((lambda t: -0.85 + 1.55 * t) if k == 4 else speed, 1, V)
        if k == 2:
            b.dot(2.25, speed(1), 3, G)
        if k >= 3:
            for i in range(11):
                t = i / 10
                b.dot(
                    -2.25 + 4.5 * t,
                    -0.85 + 1.55 * (t if k == 4 else min(t * 4, 1)),
                    2,
                    G,
                )
            b.tag("平坦的外段" if k == 3 else "质量继续增加", 0.38, -0.68, 3)
    return pair

"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import exp

from components.sky_pair import A, G, SkyPair, W


def diagram(k):
    labels = [
        ["同一距离的爆发", "峰值光度"],
        ["最亮的一天对齐", "峰后第十五天"],
        ["先测宽度和颜色", "校正后的光度"],
        ["连续观测", "用光变曲线测距"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    a.body("galaxy", 0, 0, 1.42)
    for j in range(2):
        a.body(
            "star",
            (-1) ** j * 0.68,
            0.42 - 0.84 * j,
            0.145 + j * 0.049,
            1 + j,
            [A, G][j],
        )
    b.axis()
    for j in range(2):

        def light(t, j=j):
            width = 0.125 if t < 0.31 else (0.26 + 0.115 * j if k != 3 else 0.31)
            return -0.84 + (1.31 * (1 + 0.25 * j) if k != 3 else 1.55) * exp(
                -(((t - 0.31) / width) ** 2)
            )

        b.graph(light, 1 + j, [A, G][j], w=4 - 1.8 * j)
        if k == 4:
            for h in range(8):
                b.dot(-2.25 + h * 0.56, light(h / 8), 3, W, 0.04)
    b.dash((0.36, -0.85), (0.36, 0.91), 3, W)
    b.tag("同一时刻" if k != 2 else "第 15 天", 1.28, 0.83, 3)
    return pair

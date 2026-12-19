"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import exp, sin

from components.sky_pair import A, G, L, SkyPair, W


def diagram(k):
    labels = [
        ["两种波段", "凌日亮度"],
        ["行星边缘的长光路", "气体吸收"],
        ["同一颗行星", "有效半径与深度"],
        ["逐个波段比较", "透射光谱示意"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    a.body("planet", 0, 0, 0.69, kind="uranus")
    for j in range(2):
        a.ring(0, 0, 0.75 + 0.075 * j, j + 1, [A, G][j])
        a.path(
            [(-2.32, 0.735 + 0.09 * j), (2.32, 0.735 + 0.09 * j)],
            j + 1,
            [A, G][j],
            True,
        )
    b.axis()
    if k == 4:
        b.graph(
            lambda t: (
                -0.57
                + sum(
                    0.96 * exp(-(((t - m) / 0.044) ** 2))
                    for m in [0.21, 0.47, 0.7, 0.83]
                )
            ),
            2,
            A,
        )
        b.graph(lambda t: -0.42 + 0.04 * sin(t * 34), 3, G)
    elif k == 2:
        for j in range(2):
            b.path([(-2.1, 0.48 - j), (0.1, 0.48 - j)], 1, W, True)
            b.path([(0.1, 0.48 - j), (2.1, 0.48 - j)], 2, [A, L][j], True)
        b.ring(0.1, -0.52, 0.22, 3, G)
    else:
        for j in range(2):
            b.graph(
                lambda t, j=j: (
                    0.71
                    - (1 + 0.21 * j)
                    * min(1, max(0, (0.28 + 0.01 * j - abs(t - 0.5)) * 16))
                ),
                2 + j,
                [A, G][j],
            )
            if k == 3:
                b.tag(["1%", "1.21%"][j], -1.18 + j * 2.36, -0.72, 2 + j, [A, G][j])
    return pair

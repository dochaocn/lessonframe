"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import cos, tau

from components.sky_pair import BLUE, A, G, R, SkyPair


def diagram(k):
    labels = [
        ["实验室与远方星系", "谱线位置"],
        ["发光时的格点", "接收时的格点"],
        ["尺度增加四分之一", "波长从 500 到 625 纳米"],
        ["较短的波长", "较低的频率"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    if k in [1, 3]:
        a.body("galaxy", 0, 0, 1.32)
        a.vector((1.18, 0), (2.28, 0), 1, A)
        for j in range(2):
            b.body(
                "spectrum",
                0,
                0.5 - j,
                2.19,
                1 + j,
                h=0.42,
                lines=[n * (1 + j * 0.25) for n in [414, 455, 500]],
            )
        b.path([(-0.73, 0.26), (1.095, -0.26)], 3, G)
        b.tag("500 → 625 nm", 0, -1.03, 3)
    else:
        for j, side in enumerate([a, b]):
            for n in range(-3, 4):
                side.dash(
                    (n * (0.67 + 0.1675 * j), -0.85), (n * (0.67 + 0.1675 * j), 0.85)
                )
            side.graph(
                lambda t, j=j: 0.52 * cos(tau * (5 - j) * t), 1 + j, [BLUE, R][j]
            )
            side.vector((-1.8, -0.86), (-1.8 + 4.5 / (5 - j), -0.86), 3, G)
    return pair

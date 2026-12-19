"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import cos, sin

from components.sky_pair import A, G, L, SkyPair, W


def diagram(k):
    labels = [
        ["同一条椭圆轨道", "速度增量（千米每秒）"],
        ["地心与轨道两端", "点火前速度"],
        ["边长增加相同", "新增面积比较"],
        ["近地点和远地点", "能量增量（兆焦每千克）"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    if k == 3:
        for j in range(2):
            x = -2.12 + 2.31 * j
            side = 0.83 * (2 - j)
            a.path(
                [
                    (x, -0.9),
                    (x + side, -0.9),
                    (x + side, -0.9 + side),
                    (x, -0.9 + side),
                    (x, -0.9),
                ],
                1,
                A,
            )
            a.path(
                [
                    (x + side + 0.08, -0.9),
                    (x + side + 0.08, -0.82 + side),
                    (x, -0.82 + side),
                ],
                2,
                G,
                w=6,
            )
    else:
        a.body("earth", -0.7, 0, 0.35)
        a.oval(0, 0, 2.1, 1.02, 0, L)
        for j in range(2):
            x = -2.1 + 4.2 * j
            a.dash((-0.7, 0), (x, 0), j + 1)
            speed = (-1) ** j * (0.86 if j == 0 else 0.43)
            a.vector((x, 0), (x, speed), j + 1, [A, G][j])
            if k == 1:
                a.vector((x, speed), (x, speed + (-1) ** j * 0.26), 2, W)
            if k == 2:
                arc = [
                    ((-1) ** (j + 1) * 2.1 * cos(t), (-1) ** j * 1.02 * sin(t))
                    for t in [h * (0.029 if j == 0 else 0.0145) for h in range(21)]
                ]
                a.path(arc, j + 1, [A, G][j], True)
                a.path([(-0.7, 0), arc[-1]], j + 1, [A, G][j])
    for j in range(2):
        h = [[0.95, 0.95], [1.6, 0.8], [1.61, 0.81], [1.61, 0.81]][k - 1][j]
        b.bar(-1 + j * 2, h, 2 + j, [A, G][j], 0.82)
        b.tag(
            [
                ["+0.1", "+0.1"],
                ["8 km/s", "4 km/s"],
                ["长边", "短边"],
                ["0.805", "0.405"],
            ][k - 1][j],
            -1 + j * 2,
            h - 0.7,
            2 + j,
        )
    return pair

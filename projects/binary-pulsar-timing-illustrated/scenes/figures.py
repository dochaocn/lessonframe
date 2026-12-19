"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import pi, sin

from components.sky_pair import A, G, SkyPair, V, W


def diagram(k):
    labels = [
        ["双星围绕质心转动", "到达时刻的早晚"],
        ["近星点位置", "固定周期预报"],
        ["每一圈节省的时间", "累计提前量"],
        ["两条轨道的尺度", "计时与模型"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    if k < 3:
        for j in range(2):
            a.oval(
                (2 * j - 1) * 0.42,
                0,
                1.56,
                0.77,
                1 + j,
                [A, V][j],
                marker=True,
                start=pi * j,
            )
        a.dot(0, 0, 1, W)
        b.axis(0)
        b.graph(lambda t: 0.73 * sin(4 * pi * t), 2, A)
        for j in range(3):
            b.dash((-2.25 + j * 2.25, -0.94), (-2.25 + j * 2.25, 0.94), 3, G)
    elif k == 3:
        for j in range(4):
            a.bar(-1.68 + 1.12 * j, 0.4 * (j + 1), 1, A)
            b.bar(-1.68 + 1.12 * j, 0.16 * (j + 1) * (j + 2) / 2, 2, G)
            b.tag(
                str((j + 1) * (j + 2) // 2),
                -1.68 + 1.12 * j,
                -0.69 + 0.08 * (j + 1) * (j + 2),
                3,
            )
    else:
        a.oval(0, 0, 2, 0.95, 1, V)
        a.oval(0, 0, 1.48, 0.69, 2, G, marker=True)
        b.axis()
        b.graph(lambda t: -0.84 + 1.65 * t * t, 2, A)
        for j in range(6):
            b.dot(-2.25 + 0.9 * j, -0.84 + 1.65 * (j / 5) ** 2, 3, G)
    return pair

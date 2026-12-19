"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import pi, sin

from components.sky_pair import A, G, L, SkyPair, V


def diagram(k):
    labels = [
        ["木星和木卫一", "两侧的引力差"],
        ["相同半球朝向木星", "放大潮汐形变"],
        ["形变与回弹", "拉力和响应的相位差"],
        ["三颗卫星", "公转圈数"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    a.body("planet", -1.42, 0, 0.95, kind="jupiter")
    if k != 4:
        a.dot(1.23, 0, 0, G, 0.4)
        for x, y in [(1.08, 0.16), (1.4, -0.1), (1.22, -0.21)]:
            a.dot(x, y, 0, "#A65831", 0.072)
    if k == 4:
        for j in range(3):
            a.dot(0.45 + j * 0.78, 0.75, j + 1, [G, A, V][j])
            b.bar((j - 1) * 1.53, 1.6 / 2**j, j + 1, [G, A, V][j])
            b.tag(str(4 >> j), (j - 1) * 1.53, 1.6 / 2**j - 0.68, j + 1)
    else:
        a.vector((0.84, 0.55), (-0.29, 0.55), 1, A)
        a.vector((1.62, -0.55), (0.95, -0.55), 2, G)
        if k == 3:
            b.axis(0)
            for j in range(2):
                b.graph(
                    lambda t, j=j: 0.67 * sin(4 * pi * t - 0.8 * j), 2 + j, [A, G][j]
                )
        else:
            b.oval(0, 0, 0.94, 0.94, 1, L)
            b.oval(0, 0, 1.35, 0.81, 2, A)
            b.oval(0, 0, 1.76, 0.67, 3, G, marker=True)
    return pair

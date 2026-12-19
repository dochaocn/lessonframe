"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import pi

from components.sky_pair import BLUE, G, R, SkyPair, W


def diagram(k):
    labels = [
        ["不透明的盘", "带内缘的发光盘"],
        ["底面向下出发", "穿过内缘空隙"],
        ["从相机反推光路", "不同表面留下的像"],
        ["回到视界外侧", "遮挡改变可见范围"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    for j, side in enumerate([a, b]):
        if k == 3 and j:
            side.body("disk", 0, 0, 0.79, 1, tilt=0.32)
            side.oval(0, 0, 1.01, 0.82, 2, BLUE, start=pi, span=pi)
            side.ring(0, 0, 0.72, 3, G)
            continue
        if j or k != 1:
            side.body("hole", 0, 0, 0.24)
        for y, c in [(0.045, G), (-0.045, BLUE)]:
            for s in [-1, 1]:
                side.path([(s * 0.99, y), (s * 2.29, y)], 0, c, w=5)
        side.dot(1.76, 1.05, 1, W)
        side.path([(1.33, 0.055), (1.76, 1.05)], 1, G, True)
        path = [
            (-1.56, -0.06),
            (-1.18, -0.52),
            (-0.75, -0.78),
            (-0.24, -0.84),
            (0.28, -0.65),
            (0.61, -0.28),
            (0.82, 0.22),
            (1.24, 0.7),
            (1.76, 1.05),
        ]
        if k == 1 and not j:
            path = path[:3]
        if k == 4 and j:
            path = path[:6]
        side.path(path[::-1] if k == 3 else path, 2, BLUE, True)
        if k == 4 and j:
            side.path([(0.4, -0.27), (1.55, -0.27)], 3, R, w=10)
        else:
            side.ring(*path[-1], 0.13, 3, W)
    return pair

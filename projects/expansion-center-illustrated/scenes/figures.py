"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from components.sky_pair import A, G, SkyPair


def diagram(k):
    labels = [
        ["以甲为原点", "距离和退行速度"],
        ["膨胀前后", "两张快照叠加"],
        ["对齐甲星系", "对齐乙星系"],
        ["第三个原点", "同一条速度直线"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    points = [
        (-1, 0.5),
        (0, 0),
        (0.58, -0.32),
        (0.86, 0.42),
        (-0.58, -0.47),
        (0.24, 0.49),
    ]
    for j, side in enumerate([a, b]):
        if j and k in [1, 4]:
            b.axis()
            b.graph(lambda t: -0.87 + 1.71 * t, 2, A)
            for t in [0.26, 0.45, 0.78, 0.92]:
                b.dot(4.5 * t - 2.25, -0.87 + 1.71 * t, 3, G)
        else:
            ox, oy = points[2 if k == 3 and j else 3 if k == 4 else 1]
            for x, y in points:
                u, v = x - ox, y - oy
                side.body("galaxy", u, v, 0.094, 0)
                if (u, v) != (0, 0):
                    side.path([(u, v), (1.2 * u, 1.2 * v)], 1 + j, A, True)
                    side.dot(1.2 * u, 1.2 * v, 3, G, 0.045)
            side.ring(0, 0, 0.19, 1, G)
    return pair

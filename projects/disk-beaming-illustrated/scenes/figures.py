"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import cos, pi, sin

from components.sky_pair import A, G, SkyPair, V


def diagram(k):
    labels = [
        ["正面看发光环", "斜向观察"],
        ["速度在视线上的投影", "迎面与背离"],
        ["随气体运动的视角", "向前集中的光"],
        ["顺向旋转", "反向旋转"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    if k == 1:
        a.ring(0, 0, 1.02, 1, G)
        a.body("hole", 0, 0, 0.29)
        b.body("disk", 0, 0, 0.83, 2, tilt=0.29, asym=True)
        b.vector((1.54, 0), (1.54, -1), 3, A)
        return pair
    if k == 3:
        for j, side in enumerate([a, b]):
            side.dot(0, 0, 1, G, 0.125)
            for z in range(12):
                t = z * pi / 6
                u = cos(t)
                v = (u + 0.6) / (1 + 0.6 * u) if j else u
                side.vector(
                    (0, 0), (v, sin(t) * (0.8 / (1 + 0.6 * u) if j else 1)), 2, A
                )
            side.vector((1.32, 0), (2.35, 0), 3, G)
    else:
        for j, side in enumerate([a, b]):
            side.body("disk", 0, 0, 0.83, 0, tilt=0.52 if k == 1 and not j else 0.29)
            sign = -1 if k == 4 and j else 1
            for t in [-1, 1]:
                side.vector(
                    (t * 1.51, 0), (t * 1.51, -sign * t * 0.97), 1, [V, A][t > 0]
                )
            if j or k != 1:
                for r in [1.36, 1.49, 1.62, 1.75]:
                    side.oval(
                        0,
                        0,
                        r,
                        0.29 * r,
                        2,
                        G,
                        start=-1.1 if sign == 1 else pi - 1.1,
                        span=2.2,
                    )
                side.tag("迎面", sign * 2.23, -0.89, 3, G)
            else:
                side.oval(0, 0, 1.81, 0.94, 2, G)
    return pair

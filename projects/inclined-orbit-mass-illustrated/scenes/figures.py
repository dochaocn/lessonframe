"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import pi, sin, sqrt

from components.sky_pair import A, G, SkyPair, V, W


def diagram(k):
    labels = [
        ["完整速度与投影", "视向速度"],
        ["同一轨道，改变倾角", "侧视与倾斜"],
        ["调整质量补回投影", "保持周期不变"],
        ["质量与倾角", "相同的观测振幅"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    a.body("sun", -1.65, 0, 0.44)
    a.vector((-1, 0), (0.35, 0), 1, A)
    a.vector((-1, 0), (-1 + 0.675 * sqrt(2), 0.675 * sqrt(2)), 2, G)
    a.dash((-1 + 0.675 * sqrt(2), 0.675 * sqrt(2)), (-1 + 0.675 * sqrt(2), 0), 2, W)
    a.tag(["视线方向", "倾角 45°", "质量约 ×1.41", "侧视给出下限"][k - 1], 0, -0.78, 3)
    b.axis(0)
    b.graph(lambda t: 0.82 * sin(4 * pi * t), 1, A)
    b.graph(lambda t: 0.82 * sin(4 * pi * t) / sqrt(2), 2, G)
    if k == 2:
        b.graph(lambda t: 0, 3, V)
    else:
        b.graph(
            lambda t: 0.82 * sin(4 * pi * t) * (1 if k >= 3 else 0.707), 3, W, w=1.8
        )
    return pair

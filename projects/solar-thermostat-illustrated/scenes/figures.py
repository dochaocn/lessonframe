"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import exp

from components.sky_pair import A, G, SkyPair, W


def diagram(k):
    labels = [
        ["太阳核心的压强", "升温后的聚变"],
        ["暂时固定密度", "温度和产能增幅"],
        ["核心膨胀", "温度和密度回落"],
        ["核心收缩", "轻微降温后的调节"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    a.body("sun", 0, 0, 1.01, section=True)
    a.ring(0, 0, 0.29, 1, W)
    a.ring(0, 0, 0.55, 2, A)
    for s in [-1, 1]:
        p, q = (0.62 * s, 0), (1.88 * s, 0)
        a.vector(q if k == 4 else p, p if k == 4 else q, 2, G)
    if k == 2:
        for j, h in enumerate([1, 100 * (1.01**4 - 1)]):
            b.bar(j * 2 - 1, h * 0.39, 1 + j, [A, G][j], 0.78)
            b.tag(f"+{h:.1f}%", j * 2 - 1, h * 0.39 - 0.66, 2 + j)
    else:
        b.axis(0)
        b.graph(lambda t: (-1 if k == 4 else 1) * 4 * t * exp(-4 * t), 1, A)
        b.graph(lambda t: (-1 if k == 4 else 1) * 6 * t * exp(-3.1 * t), 2, G)
        b.tag("回到平衡附近", 0.91, 0.99 if k == 4 else -0.85, 3)
    return pair

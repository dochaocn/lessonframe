"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import atan2, cos, pi, sin, sqrt, tau
from random import Random

from components.sky_pair import A, G, SkyPair, V


def diagram(k):
    labels = [
        ["背景星系本来的方向", "经过前景后的像"],
        ["随机朝向的长轴", "叠加微弱共同形变"],
        ["逐区取平均", "切向剪切"],
        ["不可见的前景", "由形变定位质量"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    rng = Random(28)
    for j in range(24):
        t = tau * j / 24
        theta = rng.uniform(0, pi)
        x, y = 1.77 * cos(t), 0.88 * sin(t)
        if k == 2:
            x, y = -2.1 + 0.6 * (j % 8), -0.7 + 0.7 * (j // 8)
        a.oval(x, y, 0.158, 0.076, 1, V, theta)
        angle = 0 if k == 2 else atan2(y, x) + pi / 2
        if k < 3:
            # 微小剪切与原有椭圆率按二倍方位角叠加。
            u = cos(2 * theta) + 0.45 * cos(2 * angle)
            v = sin(2 * theta) + 0.45 * sin(2 * angle)
            delta = 0.041 * sqrt(u * u + v * v)
            b.oval(x, y, 0.117 + delta, 0.117 - delta, 2, A, atan2(v, u) / 2)
        else:
            b.oval(x, y, 0.18, 0.053, 2, A, angle)
    if k not in (2, 4):
        a.body("galaxy", 0, 0, 0.45, 0)
    if k != 2:
        b.ring(0, 0, 0.43, 3, G)
    else:
        b.vector((-2, -1.05), (2, -1.05), 3, G)
    return pair

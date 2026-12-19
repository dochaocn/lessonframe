"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import cos, sin
from random import Random

from components.sky_pair import A, G, SkyPair, V


def diagram(k):
    labels = [
        ["星系团成员", "扣掉平均速度"],
        ["相对速度", "分布宽度"],
        ["半径相同", "速度弥散与质量"],
        ["发光物质和气体", "动力学推算"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    rng = Random(45)
    for i in range(15):
        x, y = rng.uniform(-2, 2), rng.uniform(-0.84, 0.84)
        a.body("galaxy", x, y, 0.13, 0, rotation=rng.uniform(-2, 2), seed=i)
        if i % 3 == 0:
            a.vector((x, y), (x + 0.41 * (-1) ** i, y + 0.14), 1, A)
    if k < 3:
        b.axis(0)
        for i in range(17):
            b.dot(1.98 * sin(i * 5.2), 0.62 * cos(i * 2.1), 2, A if i % 2 else V)
        b.dash((0, -0.86), (0, 0.86), 2)
        b.vector((-1.85, 0.92), (1.85, 0.92), 3, G)
    else:
        for i, val in enumerate([1, 3, 9] if k == 3 else [1, 3, 8]):
            x = (i - 1) * 1.5
            b.bar(x, val * 0.18, 1 + i, [V, A, G][i])
            b.tag(
                (
                    ["基准", "弥散 ×3", "质量 ×9"]
                    if k == 3
                    else ["恒星", "气体", "总质量"]
                )[i],
                x,
                val * 0.18 - 0.68,
                i + 1,
            )
    return pair

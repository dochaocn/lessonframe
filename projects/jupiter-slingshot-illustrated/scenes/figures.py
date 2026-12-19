"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import sqrt

from components.sky_pair import BLUE, A, G, SkyPair, V, W


def diagram(k):
    labels = [
        ["随木星飞行", "相对速率相同"],
        ["木星绕日运动", "速度首尾相接"],
        ["飞船与木星", "日心速度变化"],
        ["偏转方向相反", "合成速度减小"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    a.body("planet", 0, 0, 0.64, kind="jupiter")
    s = -1 if k == 4 else 1
    a.path(
        [
            (s * (-0.89 + 0.75 * (sqrt(t * t + 1.78**2) - 1.78)), t)
            for t in [j / 50 for j in range(-55, 56)]
        ],
        1,
        A,
        True,
    )
    a.vector((-2.1, -0.97), (-0.86, -0.97), 2, G)
    if k == 3:
        a.vector((-0.66, 0.06), (-1.39, 0.06), 3, V)
    origin = (-1.9, -0.67) if k > 1 else (0, -0.67)
    joint = (0.70, -0.67) if k > 1 else origin
    if k > 1:
        b.vector(origin, joint, 1, V)
    for j in range(2):
        end = (joint[0] + s * (2 * j - 1) * 1.2, 0.93)
        b.vector(joint, end, 2 + j, [A, G][j])
        if k > 1:
            b.vector(origin, end, 2 + j, [BLUE, W][j])
    b.tag(["10 km/s", "日心系", "动能增加", "动能减少"][k - 1], -0.34, -0.99, 3)
    return pair

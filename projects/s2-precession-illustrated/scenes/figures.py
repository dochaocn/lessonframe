"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import cos, sin, sqrt, tau

from components.sky_pair import A, G, L, SkyPair


def diagram(k):
    labels = [
        ["从黑洞指向近心点", "相邻两圈"],
        ["点质量模型", "重合的两条轴"],
        ["方向逐圈转动", "进动角已放大"],
        ["实测约 12 角分", "示意放大比较"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    for j, side in enumerate([a, b]):
        a0 = 1.83
        focus = 1.35
        side.body("hole", -focus, 0, 0.2)
        for r in range(3):
            angle = 0 if k == 2 or j == 0 else 0.148 * r
            # 绕焦点旋转后沿视线压缩纵坐标。
            points = []
            for i in range(121):
                u = focus - a0 * cos(i * tau / 120)
                v = -sqrt(a0 * a0 - focus * focus) * sin(i * tau / 120)
                points.append(
                    (
                        -focus + u * cos(angle) - v * sin(angle),
                        0.54 * (u * sin(angle) + v * cos(angle)),
                    )
                )
            side.path(points, r + 1, [L, A, G][r], True)
            side.path([(-focus, 0), points[0]], r + 1, [L, A, G][r])
        if k == 4:
            side.tag(["1° = 60′", "12′ = 0.2°"][j], 0.7, -1, 3)
    return pair

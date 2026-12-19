"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from components.sky_pair import BLUE, A, G, SkyPair, V


def diagram(k):
    labels = [
        ["光行时间乘光速", "今天的距离"],
        ["光经过时的刻度", "今天的刻度"],
        ["不同年代的路段", "换算到同一时刻"],
        ["过去光锥", "今天的粒子视界"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    if k in [1, 3]:
        for j, side in enumerate([a, b]):
            side.axis()
            if k == 1:
                side.bar(0, 1.69 * [138 / 460, 1][j], 1 + j, [A, G][j], 1.25)
                side.tag(["138 亿光年", "460 亿光年"][j], 0, [-0.15, 1.04][j], 3)
            else:
                for h in range(6):
                    side.bar(
                        -1.9 + h * 0.75,
                        0.48 if not j else 0.48 / (0.3 + 0.14 * h),
                        1 + h // 2,
                        [G, V, A][h // 2],
                        0.52,
                    )
    elif k == 2:
        for j, side in enumerate([a, b]):
            for h in range(-2, 3):
                x = h * (0.49 + 0.49 * j)
                side.dash((x, -0.88), (x, 0.88))
                side.dot(x, 0, 1 + j, G)
            side.vector(
                (-1.96 if j else -0.98, -0.59), (1.96 if j else 0.98, -0.59), 3, A
            )
    else:
        a.axis()
        a.path([(-1.93, -0.9), (0, 0.91), (1.93, -0.9)], 1, A, True)
        a.tag("今天", 0, 1.08, 2)
        b.body("earth", 0, 0, 0.18)
        b.ring(0, 0, 1.09, 2, G)
        b.ring(0, 0, 0.92, 3, BLUE)
        b.vector((0, 0), (1.09, 0), 3, G)
    return pair

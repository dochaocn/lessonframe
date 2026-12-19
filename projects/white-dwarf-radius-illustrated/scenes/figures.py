"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from components.sky_pair import BLUE, A, G, L, SkyPair, W


def diagram(k):
    labels = [
        ["低温白矮星", "同成分，同一尺度"],
        ["电子可占据的状态", "高动量状态"],
        ["质量增加", "需要更高的支撑压强"],
        ["质量与半径", "质量与平均密度"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    if k == 2:
        for j, side in enumerate((a, b)):
            for row in range(4):
                y = -0.73 + 0.48 * row
                side.path([(-1.85, y), (1.85, y)], 0, L)
                if row <= 1 + j * 2:
                    for col in range(4):
                        side.dot(
                            -1.26 + 0.84 * col, y, min(row + 1, 3), [A, G][j], 0.11
                        )
    else:
        for j in range(2):
            x = -1.14 + j * 2.28
            r = 0.86 * (1 + j) ** (-1 / 3)
            a.body("star", x, 0, r * 0.38, 0, BLUE)
            a.ring(x, 0, r, 1, W)
            a.tag(["M", "2M"][j], x, -1.05, 2)
        b.axis()
        if k != 4:
            b.graph(lambda t: 2.85 * (1 + 8 * t) ** (-1 / 3) - 1.99, 2, A)
            b.tag("质量增加 →", 0.88, 0.8, 3, G)
        else:
            b.bar(-1, 0.4, 2, A, 0.86)
            b.bar(1, 1.6, 3, G, 0.86)
            b.tag("约 4 倍", 1, 0.99, 3)
    return pair

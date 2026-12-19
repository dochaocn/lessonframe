"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from random import Random

from components.sky_pair import BLUE, A, G, R, SkyPair, W


def diagram(k):
    labels = [
        ["同一片星云诞生", "不同质量的成员"],
        ["左热，右冷", "向上光度增加"],
        ["不同年龄的星团", "主序转折点"],
        ["甲星团", "乙星团"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    for j, side in enumerate([a, b]):
        rng = Random(145)
        cut = [[0, 0], [0, 0], [0, 0.3], [0.27, 0.54]][k - 1][j]
        if k > 1:
            side.axis()
        for i in range(48):
            u = i / 48
            hot = u < cut
            x = -2.05 + 4.1 * u
            y = 0.85 - 1.62 * u + rng.uniform(-0.07, 0.07)
            if k == 1 or (k == 2 and j == 0):
                x, y = rng.uniform(-2, 2), rng.uniform(-0.84, 0.84)
            elif hot:
                x, y = (
                    -2.05 + 4.1 * cut + 3 * (cut - u),
                    0.85 - 1.62 * cut + 1.55 * (cut - u),
                )
            side.body(
                "star",
                x,
                y,
                0.03 + 0.024 * (1 - u),
                1 + j,
                R if hot or u > 0.75 else BLUE if u < 0.4 else W,
            )
        if k >= 3:
            side.ring(-2.05 + 4.1 * cut, 0.85 - 1.62 * cut, 0.17, 3, G)
        else:
            side.vector((-2, -1.09), (2, -1.09), 3, A)
    return pair

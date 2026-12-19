"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import exp, log10

from components.sky_pair import BLUE, G, SkyPair, W


def diagram(k):
    labels = [
        ["热辐射谱", "今天的微波背景"],
        ["单位波长的辐射强度", "横轴每格十倍"],
        ["波长伸长", "同一把对数尺"],
        ["约 3000 K", "约 2.7 K"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    for j, side in enumerate([a, b]):
        side.axis()
        for i in range(1, 5):
            side.dash((-2.25 + i * 0.9, -0.9), (-2.25 + i * 0.9, 0.86))
        peak = (1 + log10(1100) * j) / 5

        def planck(t, peak=peak):
            x = 4.965 * 10 ** (5 * (peak - t))
            return -0.89 + 1.7 * (x / 4.965) ** 5 * (exp(4.965) - 1) / (
                exp(min(670, x)) - 1
            )

        side.graph(planck, 1 + j, [G, BLUE][j])
        side.dot(-2.25 + 4.5 * peak, 0.81, 2, W)
        side.tag(["约 1 微米", "约 1 毫米"][j], 0.76 if not j else -0.76, 0.78, 3)
    return pair

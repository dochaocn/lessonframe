"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from random import Random

from components.sky_pair import BLUE, A, R, SkyPair


def diagram(k):
    labels = [
        ["可见光里的两团星系", "热气体轮廓"],
        ["相遇以前", "相遇以后"],
        ["透镜质量峰", "气体峰与质量峰"],
        ["气体减速", "大部分质量穿过"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    rng = Random(29)
    for side, j in [(a, 0), (b, 1)]:
        for s in [-1, 1]:
            x = s * 1.53
            for h in range(8):
                side.body(
                    "galaxy",
                    x + rng.uniform(-0.55, 0.55),
                    rng.uniform(-0.6, 0.6),
                    0.134,
                    1,
                    seed=h,
                )
            if j or k == 4:
                for r in [0.25, 0.42, 0.59]:
                    side.oval(0.45 * x, 0, r, r * 1.29, 2, R)
            if k >= 3:
                for r in [0.53, 0.72]:
                    side.oval(x, 0, r, r * 1.2, 3, BLUE)
            if k == 2 and not j:
                side.vector((x, -0.87), (0.46 * x, -0.87), 3, A)
            elif k <= 2:
                side.vector((0.46 * x, -0.87), (x, -0.87), 3, A)
    if k == 2:
        for s in [-1, 1]:
            a.oval(s * 1.53, 0, 0.54, 0.76, 2, R)
    return pair

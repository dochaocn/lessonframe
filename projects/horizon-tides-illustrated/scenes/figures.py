"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from components.sky_pair import A, G, SkyPair, W


def diagram(k):
    labels = [
        ["小黑洞的视界", "大黑洞的视界"],
        ["比较前后两球", "加速度差"],
        ["质量扩大十倍", "半径也扩大十倍"],
        ["相同初始间距", "潮汐差缩到百分之一"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    for j, side in enumerate([a, b]):
        side.body("hole", -1.54, 0, 0.37)
        side.dash((0.96, -1), (0.96, 1))
        size = [0.81, 0.0081][j] if k != 2 else 0.58
        for h in range(2):
            side.dot(0.96 + h * 0.72, 0, 1, W, 0.11)
            side.vector(
                (0.96 + 0.72 * h, -0.32 - 0.33 * h),
                (0.96 + 0.72 * h - 0.53 - size * (1 - h), -0.32 - 0.33 * h),
                2,
                [A, G][h],
            )
        side.tag(
            [
                ["M", "10 M"],
                ["前后两球", "比较箭头长度"],
                ["半径 ×1", "半径 ×10"],
                ["相对加速度 ×1", "相对加速度 ×0.01"],
            ][k - 1][j],
            0.45,
            0.79,
            3,
        )
    return pair

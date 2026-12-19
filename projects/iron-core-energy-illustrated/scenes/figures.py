"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from components.sky_pair import A, G, R, SkyPair, W


def diagram(k):
    labels = [
        ["晚年恒星分层", "每个核子的结合能"],
        ["分开与结合", "越高越难拆开"],
        ["三个氦核合成碳", "结合更紧释放能量"],
        ["铁族接近峰顶", "继续融合的能量成本"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    if k == 1:
        a.body("sun", 0, 0, 1, section=True)
        for j in range(3):
            a.ring(0, 0, 0.21 + j * 0.23, 1 + j, [W, G, A][j])
    elif k in [2, 3]:
        for j in range(3):
            for h in range(4):
                a.dot(
                    -1.85 + 0.6 * j + 0.107 * (-1) ** h,
                    0.105 * (-1) ** (h // 2),
                    1,
                    [A, G][h % 2],
                    0.096,
                )
        a.vector((-0.24, 0), (0.45, 0), 2)
        for h in range(12):
            a.dot(
                0.95 + 0.22 * (h % 4), -0.22 + 0.22 * (h // 4), 3, [A, G][h % 2], 0.095
            )
    else:
        a.body("sun", 0, 0, 0.94, section=True)
        a.ring(0, 0, 0.37, 1, W)
        a.tag("铁芯", 1.63, 0, 2)
    b.axis()
    b.path(
        [
            (-2.2, -0.78),
            (-1.91, 0.05),
            (-1.45, 0.34),
            (-0.47, 0.74),
            (0.22, 0.79),
            (1.08, 0.61),
            (2.19, 0.18),
        ],
        1,
        A,
        True,
    )
    b.dot(0.22, 0.79, 2, G)
    b.tag("铁族", 0.2, 1.04, 2)
    b.vector((-1.9, -0.12), (-1.4, 0.16), 3, G) if k < 4 else b.vector(
        (0.3, 0.58), (2.1, -0.06), 3, R
    )
    return pair

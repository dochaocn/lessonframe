"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from components.sky_pair import A, G, SkyPair, W


def diagram(k):
    labels = [
        ["大麦哲伦云", "地球收到信号的先后"],
        ["核心坍缩", "中微子穿出外层"],
        ["激波向外传播", "亮光离开星表"],
        ["从同一时刻计时", "到达顺序"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    if k == 1:
        a.body("galaxy", 0, 0, 1.38)
        a.body("star", 0.78, 0.49, 0.18, 1, G)
    else:
        a.body("sun", -0.72, 0, 0.97, section=True)
        a.ring(-0.72, 0, 0.23, 1, W)
        if k == 3:
            for j in range(3):
                a.ring(-0.72, 0, 0.38 + 0.29 * j, 1 + j, G)
        else:
            a.path([(-0.72, 0), (2.23, 0)], 2, A, True)
    for j, y in enumerate([0.48, -0.48]):
        x = -2.22 + j * 0.87
        b.path([(x, y), (x + 3.36, y)], 1 + j, [A, G][j], True)
        b.tag(["中微子", "亮光"][j], -0.69, y + 0.29, 1 + j)
        b.dash((x + 3.36, y - 0.27), (x + 3.36, y + 0.27), 3)
    b.vector((1.14, 0), (2.01, 0), 3)
    return pair

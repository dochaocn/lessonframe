"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from components.sky_pair import A, G, SkyPair, W


def diagram(k):
    labels = [
        ["同龄的主序星", "燃料储量"],
        ["不同的核心温度", "光度增长更快"],
        ["燃料与消耗速率", "剩余燃料随时间变化"],
        ["同一时间起点", "核心氢耗尽"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    a.body("sun", -1.17, 0, 0.49)
    a.body("sun", 1.16, 0, 0.93, 1, section=k == 2)
    if k <= 2:
        a.ring(1.16, 0, 0.34, 2, W)
        b.axis()
        b.graph(lambda t: -0.85 + 1.68 * t, 1, A)
        b.graph(lambda t: -0.85 + 1.68 * t**3.5, 2, G)
        b.tag("可用燃料" if k == 1 else "光度", -0.95, 0.91, 3)
    else:
        for j, label in enumerate(["1 份", "10 份"]):
            a.tag(label, -1.18 + j * 2.34, -1.06, 1)
        b.axis()
        b.graph(lambda t: 0.81 - 1.72 * t, 1, A)
        b.graph(lambda t: 0.81 - 172 * t, 2, G, hi=0.01)
        b.tag("寿命比约 1 ∶ 100", 0.77, 0.88, 3, G)
    return pair

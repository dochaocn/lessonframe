"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from components.sky_pair import A, G, R, SkyPair


def diagram(k):
    labels = [
        ["日地连线向外延伸", "同一公转节拍"],
        ["日地共转视角", "晕轨道投影"],
        ["初始位置微小偏差", "偏离随时间放大"],
        ["相同的起点", "修正前后"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    a.body("sun", -1.8, 0, 0.57)
    a.body("earth", 0.78, 0, 0.31)
    a.dash((-1.2, 0), (2.48, 0))
    a.dot(1.94, 0, 1, G)
    a.tag("L2", 1.94, -0.94, 1)
    if k == 1:
        a.vector((1.94, 0.73), (0.8, 0.73), 2, A)
    else:
        a.oval(1.94, 0, 0.38, 0.64, 2, A, marker=True)
    if k < 3:
        b.dot(0, 0, 1, G)
        b.oval(0, 0, 1.83, 0.77, 2, A, marker=True)
        b.body("ship", 1.83, 0, 0.85, 3)
    else:
        b.axis(-0.8)
        b.graph(lambda t: -0.8 + 0.065 * 1.5 ** (7.5 * t), 2, R)
        if k == 3:
            b.graph(lambda t: -0.8, 3, A)
        else:
            # 速度修正只改变之后的增长趋势，位置连续。
            b.graph(lambda t: -0.8 + 0.065 * 1.5 ** (7.5 * min(t, 0.6 - t)), 3, A)
            b.dot(-0.90, -0.8 + 0.065 * 1.5**2.25, 3, G)
        b.tag("偏差放大示意", -0.8, 0.91, 1)
    return pair

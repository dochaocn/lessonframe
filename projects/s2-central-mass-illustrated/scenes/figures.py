"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import cos, sin, sqrt, tau

from components.sky_pair import A, G, SkyPair, V, W


def diagram(k):
    labels = [
        ["S2 的天球投影", "连续多年的位置"],
        ["压扁的投影", "还原轨道平面"],
        ["长半轴保持不变", "周期与中心质量"],
        ["同一处引力中心", "不同恒星的轨道"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    for j, side in enumerate([a, b]):
        if j == 1 and k == 3:
            side.axis()
            side.graph(lambda t: 0.81 - 1.66 * (1 - (1 + 4 * t) ** (-0.5)), 2, G)
            side.tag("约 400 万个太阳", 0.38, 0.88, 3)
            continue
        a0 = 2.22
        b0 = a0 * sqrt(1 - 0.88**2)
        tilt = 0.53 if j == 0 and k < 3 else 1
        side.body("hole", -0.88 * a0, 0, 0.19)
        side.oval(0, 0, a0, b0 * tilt, 1 + j, [A, G][j], marker=True)
        # 焦点在左侧。用每年等长的时间步求偏近点角。
        for h in range(16):
            mean = tau * h / 16
            # 左侧单调递增。二分法在近日点附近也保持收敛。
            lo, hi = 0, tau
            for _ in range(48):
                E = (lo + hi) / 2
                if E + 0.88 * sin(E) < mean:
                    lo = E
                else:
                    hi = E
            side.dot(a0 * cos(E), b0 * tilt * sin(E), 2, W, 0.037)
        if k == 4:
            side.oval(-0.61, 0, 1.6, sqrt(1.6**2 - (0.88 * a0 - 0.61) ** 2), 3, V)
        else:
            side.dash((-a0, 0), (a0, 0), 3)
    return pair

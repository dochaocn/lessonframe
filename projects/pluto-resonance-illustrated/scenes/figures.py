"""本集的观测条件、构图与动画顺序。数字 0 为参照层，1 至 3 对应三个镜头。"""

from math import acos, atan2, cos, pi, sin, sqrt, tau

from components.sky_pair import BLUE, A, G, L, R, SkyPair, W


def diagram(k):
    labels = [
        ["两条轨道的俯视图", "比较日心距离"],
        ["冥王星两圈", "海王星三圈"],
        ["冥王星过近日点", "海王星在另一方位"],
        ["改动出发相位", "危险的重复也可能发生"],
    ]
    pair = SkyPair(*labels[k - 1])
    a, b = pair.left, pair.right
    # 同一倾角的投影。解出冥王星日心距离等于海王星轨道半径的交点。
    rp = 1.92
    e = 0.25
    rn = rp * (2 / 3) ** (2 / 3)
    tilt = 0.54
    minor = rp * sqrt(1 - e * e)
    E = acos((rn / rp - 1) / e) if k == 4 else pi
    x, y = rp * cos(E), minor * sin(E)
    phi = atan2(y, x + 0.48) if k == 4 else pi / 2
    for side in [a, b]:
        side.body("sun", -0.48, 0, 0.16)
        side.oval(0, 0, rp, minor * tilt, 0, L)
        side.oval(-0.48, 0, rn, rn * tilt, 0, L)
    a.oval(0, 0, rp, minor * tilt, 1, A, marker=True, start=E, span=2 * tau)
    a.dot(x, y * tilt, 2, G)
    b.oval(-0.48, 0, rn, rn * tilt, 2, BLUE, marker=True, start=phi, span=3 * tau)
    if k == 4:
        b.ring(x, y * tilt, 0.26, 3, R)
    else:
        for y in [-rn * tilt, rn * tilt]:
            b.dot(-0.48, y, 3, G)
        b.dash((-0.48, -rn * tilt), (-0.48, rn * tilt), 3, W)
    return pair

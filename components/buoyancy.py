"""水面与船体剖面。ship 的 y 为甲板基准，shell 和 displacement 共用船舷高度与外形尺寸。"""

import manimgx as m
import numpy as np

from components.classroom import THEME
from components.drawing import line as seg
from components.drawing import p, poly, rect

MUTED, GOLD, STEEL = THEME.muted, THEME.accent, "#B8D1E1"


def water(x, y, w=12, h=1.7):
    return m.VGroup(
        rect(x, y - h / 2, w, h, "#163D62", "#163D62", 0.77, 0),
        seg((x - w / 2, y), (x + w / 2, y), "#6CBFFF", 2.3),
    )


def block(x, y, w=0.82, h=0.62):
    faces = m.VGroup(
        rect(0, 0, w, h, "#CAE0EF", "#567B95", 1, 2.0),
        poly(
            [(-w / 2, h / 2), (-w * 0.29, h * 0.73), (w * 0.68, h * 0.73), (w / 2, h / 2)],
            "#C4DFED",
            "#82A7BB",
            1.5,
        ),
        poly(
            [(w / 2, -h / 2), (w * 0.68, -h * 0.23), (w * 0.68, h * 0.73), (w / 2, h / 2)],
            "#AED0E1",
            "#3D5B76",
            1.5,
        ),
    )
    return faces.shift(p(x, y))


def cargo(x, y, s=1, c="#DEA454"):
    g = m.VGroup(rect(0, 0, 0.56, 0.30, "#D8EBF3", c, 1, 1.3))
    for i in range(1, 5):
        xx = -0.28 + i * 0.112
        g.add(seg((xx, -0.11), (xx, 0.11), "#574D49", 0.65))
    return g.scale(s).move_to(p(x, y))


def ship(x, y, s=1):
    # y is the deck datum, not the bounding-box centre.
    outer = [(-2.28, 0.10), (2.43, 0.10), (2.17, -0.24), (1.62, -0.65), (-1.78, -0.65), (-2.12, -0.36)]
    hull = poly(outer, "#D3EFF4", "#4488A1", 2.7)
    belly = poly(
        [(-2.02, -0.42), (1.92, -0.42), (1.62, -0.65), (-1.78, -0.65)], "#D18E74", "#A45B44", 1.6
    )
    bridge = m.VGroup(
        rect(-1.44, 0.39, 0.64, 0.55, "#DAEBF0", "#C4E6F2", 1, 1.5),
        rect(-1.48, 0.75, 0.73, 0.19, "#DAEBF0", "#A8D6E8", 1, 1.5),
        rect(-1.47, 0.48, 0.44, 0.10, "#294857", "#284D61", 1, 1),
        seg((-1.47, 0.85), (-1.47, 1.04), MUTED, 1.4),
    )
    boxes = m.VGroup(
        *[
            cargo(i, 0.28, 0.96, c)
            for i, c in [
                (-0.82, "#D87458"),
                (-0.22, "#78B19D"),
                (0.38, "#DCAD63"),
                (0.98, "#5D9EBA"),
                (1.58, "#D87458"),
            ]
        ]
    )
    for i, c in [(-0.23, "#B7A87B"), (0.36, "#D3865D"), (0.95, "#71ADBD")]:
        boxes.add(cargo(i, 0.58, 0.94, c))
    return m.VGroup(hull, belly, bridge, boxes).scale(s, about_point=p(0, 0)).shift(p(x, y))


def shell(x, y, w=2.9, h=1.08):
    outer = [(-w / 2, 0), (-w * 0.36, -h), (w * 0.36, -h), (w / 2, 0)]
    inner = [(-w * 0.46, 0), (-w * 0.325, -h * 0.89), (w * 0.325, -h * 0.89), (w * 0.46, 0)]
    g = poly(outer + list(reversed(inner)), STEEL, "#90BDCB", 2.5, 1)
    return g.shift(p(x, y))


def displacement(x, y, wl, w=2.9, h=1.08):
    if w <= 0 or h <= 0 or not y - h < wl <= y:
        raise ValueError("宽高须为正，水线须高于船底且不高于船舷")
    bot = y - h
    half_b = w * 0.36
    hw = half_b + (wl - bot) / h * (w / 2 - half_b)
    o = poly(
        [(x - hw, wl), (x + hw, wl), (x + half_b, bot), (x - half_b, bot)], GOLD, "#A97A4F", 2, 0.45
    )
    for xx in np.linspace(x - half_b + 0.05, x + half_b - 0.30, 9):
        o = m.VGroup(o, seg((xx, bot + 0.045), (xx + 0.26, wl - 0.035), GOLD, 1.2))
    return o

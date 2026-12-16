"""天空、观察者和主虹的几何光学示意。"""

import math
import random

import manimgx as m
import numpy as np

from components.classroom import THEME as T
from components.drawing import dot, line, p, panel

FG, AQUA, EDGE = T.ink, T.primary, T.line
RED = "#FF747A"
VIOLET = "#AD8AFF"
SUN = "#FFDF94"
SPECTRUM = [RED, "#FFA05F", "#F4D767", "#A3DD79", "#55CFCB", "#6E9DFF", VIOLET]


def arc(x, y, r, a0, a1, c, w=4.8):
    a = m.VMobject(color=c, stroke_width=w)
    a.set_points_as_corners(
        [p(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(a0, a1, 88)]
    )
    return a


def sky(x, y, w, h):
    a = panel(x, y, w, h, "#142C50", EDGE, 0.75)
    g = m.VGroup(a)
    rng = random.Random(17)
    for _ in range(int(10 * w)):
        xx = x + rng.uniform(-w * 0.45, w * 0.45)
        yy = y + rng.uniform(-h * 0.40, h * 0.40)
        g.add(dot(xx, yy, rng.choice(["#2A4D70", "#355B85", "#3F6994"]), rng.uniform(0.008, 0.028)))
    return g


def rainbow(x, y, r, horizon=None, gap=0.043, width=4.9):
    if gap < 0 or r <= (len(SPECTRUM) - 1) * gap:
        raise ValueError("最内侧色带半径必须为正，间距不能为负")
    bands = m.VGroup()
    for i, col in enumerate(SPECTRUM):
        rad = r - i * gap
        if horizon is None:
            angles = (0, math.tau)
        else:
            z = (horizon - y) / rad
            if z >= 1:
                continue
            if z <= -1:
                angles = (0, math.tau)
            else:
                angles = (math.asin(z), math.pi - math.asin(z))
        bands.add(arc(x, y, rad, *angles, col, width))
    return bands


def ground(x, y, w, h):
    return m.VGroup(
        m.Rectangle(
            width=w, height=h, color="#25344C", fill_color="#1B3044", fill_opacity=1, stroke_width=0
        ).move_to(p(x, y - h / 2)),
        line((x - w / 2, y), (x + w / 2, y), "#6190AD", 1.8),
    )


def eye(x, y, s=0.32):
    return (
        m.VGroup(
            arc(0, -0.19, 0.31, 0.66, 2.49, FG, 2.4),
            arc(0, 0.19, 0.31, 3.8, 5.63, FG, 2.4),
            dot(0, 0, AQUA, 0.070),
        )
        .scale(s / 0.32)
        .shift(p(x, y))
    )


def sun(x, y, r=0.31):
    g = m.VGroup(m.Circle(radius=r, color=SUN, fill_color=SUN, fill_opacity=0.82).move_to(p(x, y)))
    for a in np.linspace(0, math.tau, 9, endpoint=False):
        g.add(
            line(
                (x + 1.15 * r * math.cos(a), y + 1.15 * r * math.sin(a)),
                (x + 1.52 * r * math.cos(a), y + 1.52 * r * math.sin(a)),
                SUN,
                2,
            )
        )
    return g


def ray(n):
    """Analytic stationary primary ray in a unit spherical-drop section."""
    if not 1 < n < 2:
        raise ValueError("主虹示意要求 1 < 折射率 < 2")

    def refract(i, N, eta):
        c = -float(np.dot(i, N))
        return eta * i + (eta * c - math.sqrt(1 - eta * eta * (1 - c * c))) * N

    b = math.sqrt((4 - n * n) / 3)
    P = np.array([-math.sqrt(1 - b * b), b])
    d = refract(np.array([1.0, 0.0]), P, 1 / n)
    Q = P - 2 * float(np.dot(P, d)) * d
    u = d - 2 * float(np.dot(d, Q)) * Q
    S = Q - 2 * float(np.dot(Q, u)) * u
    e = refract(u, -S, n)
    return (P, Q, S, e)

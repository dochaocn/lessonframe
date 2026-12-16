"""近地空间的二维插图。长度为场景单位，角度为弧度，地球轮廓为示意。"""

import math
import random

import manimgx as m
import numpy as np

from components.classroom import THEME
from components.drawing import disc, dot, line, p, plate, polyline, ring

FG, FLOW = THEME.ink, THEME.primary
W, A, G, V = FG, FLOW, THEME.accent, "#B6A4FF"
L, B, SKIN = "#597097", "#88C3FF", "#DBE8FE"
group = m.VGroup


def blank_stars(*, seed=15):
    rng = random.Random(seed)
    return m.VGroup(
        *[
            dot(
                rng.uniform(-6.13, 6.13),
                rng.uniform(-2.02, 2.36),
                rng.choice(["#18263B", "#273D57", "#2C496A"]),
                rng.uniform(0.007, 0.016),
            )
            for _ in range(48)
        ]
    )


def earth(x, y, r):
    disk = m.Circle(radius=1, color="#76AFFF", stroke_width=3.1, fill_color="#18508C", fill_opacity=1)
    lands = []
    for pts in [
        [
            (-0.83, 0.42),
            (-0.62, 0.65),
            (-0.36, 0.76),
            (-0.17, 0.67),
            (-0.20, 0.53),
            (-0.38, 0.41),
            (-0.31, 0.28),
            (-0.43, 0.18),
            (-0.54, 0.26),
            (-0.73, 0.28),
            (-0.83, 0.32),
        ],
        [
            (-0.44, 0.11),
            (-0.23, 0.12),
            (-0.03, -0.05),
            (-0.15, -0.21),
            (-0.24, -0.48),
            (-0.38, -0.64),
            (-0.44, -0.49),
            (-0.39, -0.25),
            (-0.51, -0.06),
        ],
        [
            (0.05, 0.43),
            (0.20, 0.66),
            (0.60, 0.65),
            (0.84, 0.42),
            (0.77, 0.30),
            (0.53, 0.24),
            (0.48, 0.12),
            (0.31, 0.25),
            (0.17, 0.14),
            (0.07, 0.29),
        ],
        [
            (0.03, 0.08),
            (0.25, 0.18),
            (0.43, 0.01),
            (0.29, -0.13),
            (0.22, -0.37),
            (0.07, -0.32),
            (-0.04, -0.11),
        ],
        [(0.53, -0.31), (0.71, -0.29), (0.82, -0.39), (0.71, -0.57), (0.51, -0.57), (0.45, -0.43)],
    ]:
        lands.append(
            m.Polygon(
                *[p(*pt) for pt in pts],
                color="#67C5AC",
                fill_color="#67C5AC",
                fill_opacity=0.8,
                stroke_width=1.15,
            )
        )
    glow = ring(0, 0, 1.055, "#468BD5", 4, 0.29)
    g = m.VGroup(glow, disk, *lands)
    return g.scale(r).shift(p(x, y))


def satellite(x, y, s=1, c=FLOW):
    hull = m.RoundedRectangle(
        width=0.23,
        height=0.28,
        corner_radius=0.035,
        color=FG,
        fill_color="#C7E3EF",
        fill_opacity=1,
        stroke_width=1.6,
    )
    body = [hull, line((-0.45, 0), (0.45, 0), FG, 1.5)]
    for x1 in (-0.32, 0.32):
        a = m.Rectangle(
            width=0.29, height=0.16, color=c, fill_color="#274B78", fill_opacity=1, stroke_width=1.6
        ).move_to(p(x1, 0))
        body.extend(
            [
                a,
                line((x1 - 0.04, -0.07), (x1 - 0.04, 0.07), c, 0.8),
                line((x1 + 0.04, -0.07), (x1 + 0.04, 0.07), c, 0.8),
            ]
        )
    return m.VGroup(*body).scale(s).move_to(p(x, y))


def circle_arc(cx, cy, r, phi, c=FLOW):
    return polyline([(cx + r * math.sin(a), cy + r * math.cos(a)) for a in np.linspace(0, phi, 120)], c)


def launch(cx, cy, R, r0, f, c):
    """水平发射，f 为初速与圆轨道速度比。返回到首次触地或一整圈的路径及末点。"""
    if not 0 < R <= r0 or not 0 < f <= 1:
        raise ValueError("需要 0 < 地球半径 <= 初始地心距且 0 < 速比 <= 1")
    ecc = 1 - f * f
    semi = r0 * f * f
    contact = math.tau
    if f < 1 and semi / (1 + ecc) <= R:
        contact = math.acos(max(-1.0, min(1.0, (1 - semi / R) / ecc)))
    points = []
    for a in np.linspace(0, contact, 148):
        r = semi / (1 - ecc * math.cos(a))
        points.append((cx + r * math.sin(a), cy + r * math.cos(a)))
    return polyline(points, c, 4.3), points[-1]


def detailed_satellite():
    # 局部横轴沿轨道切线，天线朝地心。
    obj = m.VGroup()

    def plate(x, y, width, height, color):
        obj.add(
            m.Rectangle(
                width=width, height=height, stroke_width=0, fill_color=color, fill_opacity=1
            ).move_to(p(x, y))
        )

    plate(0, 0, 1.68, 0.13, "#AAC5E5")
    for side in [-1, 1]:
        x = 1.38 * side
        plate(x, 0, 1.46, 0.86, "#CAE9FF")
        for i in range(6):
            for j in range(3):
                plate(
                    x + (i - 2.5) * 0.232,
                    (j - 1) * 0.263,
                    0.21,
                    0.24,
                    ["#18438E", "#225FB6", "#3880DF"][(i + j) // 3],
                )
        plate(x, -0.44, 1.46, 0.055, "#638EB8")
    plate(0, 0.04, 0.94, 0.89, "#F8B742")
    plate(0, 0.18, 0.94, 0.55, "#FFDB70")
    plate(0, -0.34, 0.94, 0.16, "#E68732")
    for x in [-0.42, 0.42]:
        plate(x, 0.02, 0.075, 0.92, THEME.ink)
    for x in [-0.15, 0, 0.15]:
        plate(x, 0.17, 0.07, 0.22, "#714326")
    plate(0, 0.54, 0.53, 0.13, "#A2C5DF")
    plate(0, 0.66, 0.38, 0.12, THEME.ink)
    plate(0, -0.52, 0.17, 0.24, "#B2C7DD")
    for x in [-0.52, 0.52]:
        obj.add(line((x, -0.87), (0, -1.24), "#D0E5F9", 2))
    obj.add(
        m.Arc(
            radius=0.58,
            start_angle=0,
            angle=math.pi,
            arc_center=p(0, -0.94),
            fill_color="#F5F9FF",
            fill_opacity=1,
            stroke_width=0,
        ).stretch(0.58, 1, about_point=p(0, -0.94)),
        dot(0, -1.24, THEME.accent, 0.09),
    )
    return obj


def small_station(x, y):
    obj = group(
        plate(0, 0, 1.42, 0.075, "#C1D4ED", 0.04),
        plate(0, 0, 0.304, 0.492, W, 0.09),
        plate(0, 0.012, 0.34, 0.111, V, 0.04),
    )
    for d in [-1, 1]:
        for j in range(3):
            obj.add(
                plate(d * (0.285 + 0.166 * j), 0, 0.153, 0.386, "#64AAFF", 0.011),
                plate(d * (0.285 + 0.166 * j), 0.018, 0.122, 0.31, "#325098", 0.009),
            )
        obj.add(line((0.232 * d, 0), (0.686 * d, 0), "#C1D4ED", 1.1))
    return obj.shift(p(x, y))


def stars(cover=False, *, seed=408, size=1):
    """为标题或演示区留白，size 调整星点的半径。"""
    rng = random.Random(seed)
    field = group()
    for i in range(185 if cover else 70):
        x, y = rng.uniform(-7, 7), rng.uniform(-3.94, 3.94) if cover else rng.uniform(-2, 2.32)
        if cover and x < 0.9 and abs(y) < 2.6:
            continue
        if not cover and abs(x) < 5.6:
            continue
        field.add(
            disc(x, y, rng.choice(["#516A9F", "#274163", "#384375"]), size * rng.uniform(0.006, 0.018))
        )
    return field


def _poly(vertices, c):
    return m.Polygon(*[p(x, y) for x, y in vertices], fill_color=c, fill_opacity=1, stroke_width=0)


def shaded_earth(x, y, r):
    sea = group(
        ring(0, 0, 1.05, "#2463A4", 9, 0.35),
        disc(0, 0, "#132D59", 1),
        disc(-0.07, 0.065, "#194575", 0.90),
        disc(-0.18, 0.16, "#255C98", 0.744),
    )
    for pts in [
        [
            (-0.86, 0.35),
            (-0.68, 0.62),
            (-0.33, 0.81),
            (-0.09, 0.69),
            (-0.19, 0.51),
            (-0.39, 0.40),
            (-0.33, 0.21),
            (-0.48, 0.09),
            (-0.63, 0.27),
        ],
        [
            (-0.52, 0.04),
            (-0.29, 0.12),
            (-0.12, -0.03),
            (-0.01, -0.14),
            (-0.21, -0.34),
            (-0.38, -0.72),
            (-0.43, -0.41),
            (-0.57, -0.24),
        ],
        [
            (0.1, 0.63),
            (0.3, 0.74),
            (0.55, 0.65),
            (0.87, 0.34),
            (0.62, 0.32),
            (0.39, 0.13),
            (0.31, 0.25),
            (0.13, 0.22),
            (0.02, 0.39),
        ],
        [(0.04, 0.08), (0.25, 0.14), (0.44, -0.03), (0.24, -0.39), (0.09, -0.36), (-0.02, -0.11)],
        [(0.49, -0.43), (0.73, -0.32), (0.78, -0.53), (0.54, -0.59)],
    ]:
        sea.add(_poly(pts, "#56B7B2"))
    for cx, cy, w in [
        (-0.28, 0.52, 0.62),
        (0.36, 0.48, 0.32),
        (0.55, -0.18, 0.49),
        (-0.45, -0.22, 0.65),
        (-0.08, -0.65, 0.32),
    ]:
        sea.add(plate(cx, cy, w, 0.044, "#C1E6FF", 0.021))
    sea.add(ring(0, 0, 1, B, 2.8))
    return sea.scale(r, about_point=m.ORIGIN).shift(p(x, y))


def station(x, y, k=1, tilt=0):
    # 桁架、四对太阳翼和舱段分别绘制，保留翼板的细栅线。
    g = group(plate(0, 0, 4.9, 0.19, "#607597"), plate(0, 0.036, 4.9, 0.056, SKIN))
    for d in (-1, 1):
        for i in range(2):
            u = d * (1.22 + 0.89 * i)
            g.add(plate(u, 0, 0.1, 2.18, "#EDB965"))
            for sign in (-1, 1):
                v = sign * 0.76
                g.add(
                    plate(u, v, 0.76, 1.17, "#F3BE78", 0.025),
                    plate(u, v, 0.707, 1.11, "#344898", 0.015),
                    plate(u - 0.175, v, 0.32, 1.08, "#4967BF"),
                    plate(u, v, 0.028, 1.09, B),
                )
                for j in range(-2, 3):
                    g.add(plate(u, v + j * 0.186, 0.705, 0.017, "#97B8F2"))
        g.add(
            plate(d * 0.63, 0, 0.24, 0.94, L, 0.045),
            plate(d * 0.615, 0.06, 0.2, 0.79, SKIN, 0.035),
            plate(d * 0.62, 0.06, 0.21, 0.09, V),
            plate(d * 0.53, 0, 0.53, 0.26, W, 0.04),
        )
    g.add(plate(0, 0, 0.34, 2.28, L, 0.08))
    for yy, h in [(-0.81, 0.52), (0, 0.75), (0.79, 0.51)]:
        g.add(
            plate(0, yy, 0.59, h, "#8DAACE", 0.098),
            plate(-0.037, yy + 0.015, 0.48, h - 0.03, SKIN, 0.077),
            plate(-0.143, yy + 0.019, 0.145, h - 0.065, W, 0.047),
            plate(0, yy - h * 0.24, 0.58, 0.066, V),
        )
    g.add(
        plate(0, 0, 1.11, 0.37, SKIN, 0.06),
        disc(0, 0, W, 0.28),
        disc(0, 0, L, 0.205),
        disc(0, 0, "#163568", 0.162),
        disc(-0.048, 0.05, A, 0.06),
        plate(0, -1.15, 0.42, 0.09, G, 0.02),
    )
    return g.scale(k, about_point=m.ORIGIN).rotate(tilt, about_point=m.ORIGIN).shift(p(x, y))


def rim_stars(cover=False, *, seed=505):
    g = group()
    rng = random.Random(seed)
    for i in range(220):
        x, y = rng.uniform(-7, 7), rng.uniform(-3.9, 3.9)
        if cover and (x < 1.45 and abs(y) < 2.8):
            continue
        if not cover and (abs(x) < 6.27 or abs(y) > 2.29):
            continue
        radius = rng.uniform(0.008, 0.022)
        g.add(disc(x, y, rng.choice([L, "#364C71", "#304465"]), radius))
    return g

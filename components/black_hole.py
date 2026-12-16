"""黑洞与时钟示意。吸积盘采用投影和示意增亮，不模拟真实光线追踪。"""

import math
import random

import manimgx as m
import numpy as np

from components.drawing import line as seg
from components.drawing import p

CYAN, GOLD, TANGERINE = "#62DFFF", "#FFCB69", "#FF975E"


def disk_project(r, a, tilt):
    return (r * math.cos(a), r * math.sin(a) * tilt, 0)


def gain(angle, beta=0.45):
    # Qualitative directional proxy with relativistic Doppler factor.
    return (math.sqrt(1 - beta**2) / (1 - beta * math.cos(angle))) ** 3


def cyl(x, y, r=1.03, boundary=CYAN):
    return m.Circle(
        radius=r, color=boundary, stroke_width=2.6, fill_color="#030509", fill_opacity=1
    ).move_to(p(x, y))


def orbit(x, y, r, tilt, start, end, c, w, offset=0):
    o = m.VMobject(color=c, stroke_width=w)
    o.set_points_as_corners(
        [
            p(x + q[0], y + q[1] + offset)
            for a in np.linspace(start, end, 55)
            for q in [disk_project(r, a, tilt)]
        ]
    )
    return o


def disk(tilt=0.34, asym=False):
    back = m.VGroup()
    front = m.VGroup()
    for k in range(13):
        r = 1.3 + 0.109 * k
        color = ["#FFC776", "#F59848", "#E97736", "#C45424", "#963918"][min(k // 3, 4)]
        if asym:
            for i in range(24):
                a = i * math.tau / 24
                v = min(1, 0.16 + 0.34 * gain(a))
                col = f"#{int(255 * v):02x}{int(156 * v):02x}{int(68 * v):02x}"
                (back if i < 12 else front).add(orbit(0, 0, r, tilt, a, a + math.tau / 24, col, 2.8))
        else:
            back.add(orbit(0, 0, r, tilt, 0, math.pi, color, 2.2))
            front.add(orbit(0, 0, r, tilt, math.pi, math.tau, color, 2.2))
    return m.VGroup(back, cyl(0, 0, 0.93, "#563A39"), front)


def path_piece(path, t, c=GOLD):
    q = path.point_from_proportion(t)
    return m.Dot(q, color=c, radius=0.07)


def _circle(r, x, y, c, fill=0, w=2):
    return m.Circle(radius=r, color=c, stroke_width=w, fill_color=c, fill_opacity=fill).move_to(p(x, y))


def _spot(x, y, color=CYAN, r=0.055):
    return m.Dot(p(x, y), color=color, radius=r)


def hole(x, y, scale=1):
    """投影环是课程图标，不代表时钟实验的物质分布或观测图。"""
    g = m.VGroup()
    rng = random.Random(85)
    for j in range(36):
        sx, sy = rng.uniform(-2.5, 2.5), rng.uniform(-1.4, 1.4)
        if sx * sx + sy * sy > 0.42:
            g.add(
                _spot(sx, sy, rng.choice(["#22394F", "#39546B", "#51657B"]), rng.uniform(0.010, 0.022))
            )
    for k in range(12):
        r = 1.10 + k * 0.073
        oval = m.Ellipse(
            width=2 * r,
            height=0.39 * r,
            color=["#A64C31", "#E57340", "#F3A563", "#FFD99A"][min(3, (11 - k) // 3)],
            stroke_width=(1.3 + 1.4 * (1 - k / 12)),
        )
        oval.rotate(0.18)
        g.add(oval)
    g.add(m.Circle(radius=0.78, fill_color="#050A12", color="#E59660", fill_opacity=1, stroke_width=1.6))
    arc = m.Arc(radius=0.83, start_angle=0.33, angle=2.23, color=TANGERINE, stroke_width=3.2)
    g.add(arc)
    return g.scale(scale).move_to(p(x, y))


def clock(x, y, c, r=0.84):
    face = _circle(r, x, y, c, 0, 2.5)
    marks = m.VGroup()
    for i in range(12):
        a = math.pi / 2 + i * math.tau / 12
        inner = r * (0.81 if i % 3 == 0 else 0.87)
        outer = r * 0.93
        marks.add(
            seg(
                (x + inner * math.cos(a), y + inner * math.sin(a)),
                (x + outer * math.cos(a), y + outer * math.sin(a)),
                c,
                2.0 if i % 3 == 0 else 1.2,
            )
        )
    hand = seg((x, y), (x, y + r * 0.70), c, 4)
    return m.VGroup(face, marks, _spot(x, y, c, 0.049)), hand

import json, math
from pathlib import Path
import numpy as np
import manimgx as m
from components.classroom import text
from components.guided import guided_steps
from components.astronomy import rim_stars, blank_stars
from components.drawing import p, line, dash, disc, ring, arrow, poly, polyline
from components.optics import arc
from components.space_view import star_point as star
from components.orbital_art import relief_earth

W = "#FFF5DE"
G = "#FFBF5E"
A = "#65E8E0"
V = "#C1AFFB"
B = "#84BCFF"
L = "#526B93"
D = "#0B162C"
g = m.Group
pi = math.pi
tau = math.tau
rad = math.radians
root = Path(__file__).resolve().parents[1]


def txt(s, x, y, c=W, size=26):
    return text(s, size=size, color=c).move_to(p(x, y))


def earth(x, y, r):
    z = relief_earth(480)
    z.width = 2.24 * r
    return z.move_to(p(x, y))


def at(x, y, r, t):
    return (x + r * math.cos(t), y + r * math.sin(t))


def show(*items):
    return lambda: [m.FadeIn(z) for z in items]


def trace(*items):
    return lambda: [m.Create(z) for z in items]


def teach(s, i):
    sc = json.loads((root / "storyboard.json").read_text())["scenes"][i - 1]
    d = sc["parameters"]
    heading = txt(
        json.loads((root / "project.json").read_text())["title"]
        if i == 1
        else sc["title"],
        0,
        2.92,
        W,
        42,
    )
    if heading.width > 11.85:
        heading.width = 11.85
    base, steps = diagram(i, d)
    field = g(
        rim_stars(),
        blank_stars(),
        line((-6.06, 2.39), (6.06, 2.39), L, 1.3),
        line((-6.06, 2.39), (-5.12, 2.39), V, 5),
        txt(NOTE, 4.89, 3.49, V, 19),
        base,
    )
    cues = [txt(c, 0, -1.68, G if j == 3 else A, 30) for j, c in enumerate(d["cues"])]
    guided_steps(
        s,
        heading,
        field,
        cues,
        steps,
        [shot["narration"][0]["text"] for shot in sc["shots"]],
    )


NOTE = "星轨示意 · 时间压缩"


def cross(x, y):
    return g(
        line((x - 0.12, y), (x + 0.12, y), V, 3),
        line((x, y - 0.12), (x, y + 0.12), V, 3),
    )


def field(x, y, wide):
    return poly(
        [
            (x - wide, y - 0.1),
            (x - wide * 0.7, y + 0.13),
            (x - wide * 0.4, y - 0.09),
            (x, y + 0.06),
            (x + wide * 0.35, y - 0.13),
            (x + wide * 0.7, y + 0.16),
            (x + wide, y - 0.01),
            (x + wide, y - (0.82 if wide < 4 else 0.29)),
            (x - wide, y - (0.82 if wide < 4 else 0.29)),
        ],
        "#284370",
    )


def sweep(stars, x, y, rr, aa, span, c):
    return lambda: [
        anim
        for z, r, t, k in zip(stars, rr, aa, c)
        for anim in (
            m.Rotate(z, angle=span, about_point=p(x, y), rate_func=m.linear),
            m.Create(arc(x, y, r, t, t + span, k, 2.7), rate_func=m.linear),
        )
    ]


def diagram(i, d):
    y = 0.54
    if i == 1:
        rr = [0.12, 0.5, 0.85, 1.18, 1.46, 1.06, 0.72, 0.94, 1.42, 1.29]
        aa = [0.1, 2.3, 3.7, 1.18, 4, 5, 0.3, 1.52, 6, 2.1]
        colors = [G, A, B, W, V] * 2
        points = [star(*at(0, y, r, t), 0.047, k) for r, t, k in zip(rr, aa, colors)]
        return g(field(0, -0.95, 5.6), *points), [
            show(txt("正北", -4.5, -0.36, V)),
            sweep(points, 0, y, rr, aa, 0.5, colors),
            sweep(
                points,
                0,
                y,
                rr,
                [t + 0.5 for t in aa],
                rad(d["turn_deg"]) - 0.5,
                colors,
            ),
            show(
                ring(0, y, 0.29, G, 3),
                txt("北极星", 3.31, 1.04, G),
                line((0.35, y), (2.74, 0.98), G, 2),
            ),
        ]
    if i == 2:
        return g(earth(-3, -0.02, 0.99), ring(3, y, 1.43, L, 2)), [
            trace(
                polyline(
                    [
                        (-3 + 1.35 * math.cos(t), -0.07 + 0.32 * math.sin(t))
                        for t in np.linspace(pi, tau, 52)
                    ],
                    A,
                    4,
                ),
                arrow((-1.95, -0.27), (-1.67, 0.02), A, 3),
            ),
            show(disc(-2.32, 0.67, G, 0.083), txt("观测点", -1.24, 0.7, G)),
            trace(arrow((-3, -1.16), (-3, 2.08), V, 4)),
            show(
                cross(3, y),
                star(3.38, 0.78, 0.085, G),
                txt("北极星", 3.38, 1.24, G),
                txt("天球北极", 3, -0.06, V),
            ),
        ]
    if i == 3:
        rr = [0.30, 1.50]
        pts = [star(r, y, 0.064, c) for r, c in zip(rr, [G, A])]
        a = rad(d["turn_deg"])
        return g(cross(0, y), *(ring(0, y, r, L, 1.7) for r in rr), *pts), [
            show(dash((0, y), (1.71, y), V)),
            sweep(pts, 0, y, rr, [0, 0], a, [G, A]),
            trace(arc(0, y, 1.50, 0, a, A, 7)),
            trace(arc(0, y, 0.30, 0, a, G, 7)),
        ]
    z = star(1.18, y, 0.091, G)
    return g(z, cross(0, y), txt("局部放大", -4.52, 1.76, V)), [
        show(txt("天球北极", 0, -0.05, V)),
        show(dash((0.16, y), (1.08, y), B, 2)),
        show(ring(1.18, y, 0.2, W, 2)),
        sweep([z], 0, y, [1.18], [0], rad(d["turn_deg"]), [G]),
    ]


def poster(wide):
    return g(
        *(
            arc(0, 0, r, t, t + 1.82, c, 4)
            for r, t, c in zip(
                np.linspace(0.33, 2.91, 24), np.arange(24) * 2.32, [V, B, A, W] * 6
            )
        ),
        star(0.12, 0.13, 0.164, G),
        field(0, -2.27, 3.68 if wide else 2.94),
    )

import json, math
from pathlib import Path
import manimgx as m
from components.classroom import text
from components.guided import guided_steps
from components.astronomy import rim_stars, blank_stars
from components.drawing import p, line, dash, ring, panel, polyline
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


def move(obj, x, y):
    return m.Transform(obj, obj.copy().shift(p(x, y)), rate_func=m.linear)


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


NOTE = "虚构星图 · 非等比"
points = [(-4.21, 1.53), (-2.27, -0.62), (-0.42, 1.11), (1.64, -0.36), (4.09, 1.66)]
colors = [B, V, G, A, W]


def stars():
    return [star(*z, 0.103, c) for z, c in zip(points, colors)]


def diagram(i, d):
    if i == 1:
        st = stars()
        return g(*st), [
            show(*(ring(*z, 0.21, c, 2) for z, c in zip(points, colors))),
            trace(polyline(points, L, 3)),
            show(*(ring(*z, 0.35, G, 3) for z in points[2:4])),
            show(dash((-0.42, -0.98), (1.64, -0.98), G, 3)),
        ]
    if i == 2:
        st = stars()

        def turn():
            return [
                m.UpdateFromAlphaFunc(
                    z,
                    lambda obj, f, x=x, y=y, h=h: obj.move_to(
                        p(x * math.cos(pi * f / 2) + h * math.sin(pi * f / 2), y)
                    ),
                )
                for z, (x, y), h in zip(st, points, [0.69, -0.49, -3.23, 3.06, 1.97])
            ]

        labels = g(txt("金色", -0.42, 1.84, G), txt("青色", 1.64, -0.99, A))
        return g(*st), [
            show(labels),
            lambda: [m.FadeOut(labels), *turn()],
            trace(line((-3.23, -1.03), (3.06, -1.03), G, 4)),
            show(txt("近", -4.2, -1.03), txt("远", 4.2, -1.03)),
        ]
    x, y = -4.87, 0.49
    if i == 3:
        a = at(x, y, 9.7 * d["near"] / d["far"], 0.13)
        b = at(x, y, 9.7, -0.107)
        return g(earth(x, y, 0.32)), [
            trace(*(line((x, y), at(x, y, 10, v), L, 2) for v in [0.13, -0.107])),
            show(star(*a, 0.089, G), txt("10 光年", a[0], 1.37, G)),
            show(star(*b, 0.091, A), txt("100 光年", b[0], 0.07, A)),
            show(
                line((a[0], -0.93), (b[0], -0.93), V, 3),
                txt("100 − 10 = 90", 0.28, -0.59, V),
            ),
        ]
    near = star(x + 1.3, y + 0.22, 0.106, G)
    return g(
        earth(x, y, 0.31),
        line((x, y), (x + 6.5, y + 1.1), L, 3),
        line((x, y), (x + 6.5, y - 1.1), L, 3),
        star(x + 6.5, y - 1.1, 0.10, A),
        near,
        panel(4.22, y, 3.29, 2.84),
    ), [
        show(
            star(3.79, 1.06, 0.096, G),
            star(4.64, 0.04, 0.096, A),
            txt("星图", 4.22, 1.65, V),
        ),
        lambda: [move(near, 3.9, 0.66)],
        show(ring(near.get_center()[0] + 3.9, y + 0.88, 0.26, G, 2)),
        show(ring(3.79, 1.06, 0.26, G, 3)),
    ]


def poster(wide):
    return g(
        polyline(points, B, 5),
        *stars(),
        earth(-1.8, -2.11, 0.91),
        line((-1.41, -1.34), points[2], G, 3),
        line((-0.91, -1.98), points[3], A, 3),
    )

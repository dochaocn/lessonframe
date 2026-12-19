import json, math
from pathlib import Path
import numpy as np
import manimgx as m
from components.classroom import text
from components.guided import guided_steps
from components.astronomy import rim_stars, blank_stars
from components.drawing import p, line, dash, disc, ring, arrow, poly
from components.space_view import star_point as star
from components.galaxy_art import spiral_galaxy as galaxy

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


def el(x, y, rx, ry, c=L, w=2):
    return m.Ellipse(
        width=2 * rx, height=2 * ry, stroke_color=c, stroke_width=w
    ).move_to(p(x, y))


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


NOTE = "银盘示意 · 非等比"


def night():
    rng = np.random.default_rng(201)
    return g(
        *(
            disc(
                x,
                0.5 + 0.176 * x + np.clip(rng.normal(0, 0.24), -0.66, 0.66),
                c,
                rng.uniform(0.008, 0.034),
            )
            for x, c in zip(rng.uniform(-5.2, 5.2, 270), [B, V, W] * 90)
        )
    )


def glow():
    # Small overlapping patches fade along the edge of the star field.
    rng = np.random.default_rng(39)
    clouds = []
    for x in np.linspace(-5, 5, 87):
        y = 0.5 + 0.176 * x + rng.normal(0, 0.078)
        radius = rng.uniform(0.14, 0.38)
        for width in (0.58, 1, 1.42):
            clouds.append(disc(x, y, B, radius * width).set_fill(opacity=0.018))
    return g(*clouds)


def hill():
    return poly(
        [
            (-5.8, -1.21),
            (-5.8, -0.79),
            (-4.4, -0.56),
            (-2.86, -0.98),
            (-1.36, -0.64),
            (0.84, -0.87),
            (2.47, -0.44),
            (3.91, -0.77),
            (5.8, -0.38),
            (5.8, -1.21),
        ],
        "#172D46",
    ).set_z_index(2)


def diagram(i, d):
    y = 0.49
    if i == 1:
        return g(blank_stars(seed=17), hill()), [
            show(glow()),
            show(night()),
            show(ring(0.44, 0.55, 0.47, G, 3)),
            trace(*(line((-3, 0.0 + t), (3, 1.056 + t), A, 2) for t in [-0.44, 0.44])),
        ]
    if i == 2:
        return g(
            galaxy(-3, y, 2.34, inclination=0.67, rotation=0.0),
            galaxy(3, y, 2.76, inclination=0.145, rotation=0),
        ), [
            show(txt("斜上方", -5, 1.95, V)),
            show(txt("侧面", 4.85, 1.95, V)),
            show(
                *(
                    g(
                        star(x, y, 0.065, G),
                        ring(x, y, 0.175, G, 2),
                        txt("太阳", x + 0.64, 1.13, G),
                    )
                    for x in [-1.82, 4.37]
                )
            ),
            trace(
                arrow((4.37, y), (4.37, 1.81), A, 4), arrow((4.37, y), (1.03, y), G, 4)
            ),
        ]
    if i == 3:
        h = d["thickness"]
        x = 2.68
        return g(
            galaxy(0, y, 5.49, inclination=0.14, rotation=0),
            star(x, y, 0.10, G),
            txt("太阳", 3.39, -0.36, G),
            *(dash((-5.42, y + j * h), (5.42, y + j * h), L) for j in [-1, 1]),
        ), [
            show(
                poly(
                    [(x, y), (x - 0.22, y + 1.5), (x + 0.22, y + 1.5)], A, opacity=0.24
                ),
                poly(
                    [(x, y), (x - 1.5, y - 0.22), (x - 1.5, y + 0.22)], G, opacity=0.24
                ),
            ),
            trace(arrow((x, y), (x, 2.12), A, 4)),
            trace(arrow((x, y), (-5.19, y), G, 4)),
            show(
                *(
                    star(t, y + 0.19 * math.sin(4 * t), 0.035, W)
                    for t in np.linspace(-4.75, 2.16, 22)
                )
            ),
        ]
    source = (1.18, y)
    top = g(galaxy(0, y, 3.53, inclination=0.46, rotation=0), star(*source, 0.084, G))
    ray = arrow(source, (-0.79, y), G, 4)
    loop = el(*source, 1.97, 0.91, A, 2)
    return top, [
        show(ray),
        lambda: [
            m.UpdateFromAlphaFunc(
                ray,
                lambda z, t: z.put_start_and_end_on(
                    p(*source),
                    p(1.18 - 1.97 * math.cos(pi * t), y + 0.91 * math.sin(pi * t)),
                ),
            )
        ],
        show(loop),
        lambda: [
            m.FadeOut(loop),
            m.FadeOut(top),
            m.FadeOut(ray),
            m.FadeIn(g(glow(), night(), hill())),
        ],
    ]


def poster(wide):
    return g(
        galaxy(0, 0, 3.57, inclination=0.37 if wide else 0.54, rotation=0.43),
        star(1.54, 0.64, 0.095, G),
        line((1.54, 0.64), (-2.3, -0.98), G, 3),
        line((1.54, 0.64), (0.94, 1.98), A, 3),
    )

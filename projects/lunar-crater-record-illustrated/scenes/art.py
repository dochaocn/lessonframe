import json, math
from pathlib import Path
import numpy as np
import manimgx as m
from components.classroom import text
from components.guided import guided_steps
from components.astronomy import rim_stars, blank_stars
from components.drawing import p, line, dash, disc, ring, arrow, poly, polyline
from components.space_view import crater_profile as pit
from components.planet_art import planet_surface as planet
from components.lunar_art import lunar_globe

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


NOTE = "剖面示意 · 时间压缩"


def diagram(i, d):
    if i == 1:
        return g(lunar_globe(-3, 0.54, 1.57, 0.77, 0.23)), [
            show(ring(-2.55, 0.44, 0.49, G, 3)),
            trace(pit(2.82, 0.56, 1.52)),
            show(*(ring(x, 0.79, 0.19, A, 3) for x in [1.3, 4.34])),
            trace(
                arrow((2.82, -0.94), (2.82, -0.26), B, 3),
                arrow((1.3, 1.82), (1.3, 1.04), A, 3),
            ),
        ]
    if i == 2:
        rock = planet(-1.8, 1.88, 0.24, "mars")
        soil = line((-4.95, 0.05), (4.95, 0.05), W, 5)
        bright = ring(0, 0.05, 0.5, G, 7)

        def eject():
            paths = [
                polyline(
                    [
                        (b * t * r, 0.09 + 4 * t * (1 - t) * h)
                        for t in np.linspace(0, 1, 40)
                    ],
                    G,
                    2,
                )
                for b in [-1, 1]
                for r, h in [(3.4, 1.26), (4.26, 1.68), (3.09, 0.88)]
            ]
            return (
                [m.FadeOut(bright)]
                + [
                    m.MoveAlongPath(disc(0, 0.09, G, 0.07), z, rate_func=m.linear)
                    for z in paths
                ]
                + [m.Create(z) for z in paths]
            )

        return g(soil, rock), [
            lambda: [move(rock, 1.8, -1.59)],
            lambda: [
                m.FadeOut(rock),
                m.FadeIn(bright),
                m.Transform(soil, pit(0, 0.05, 3, 0.77, 0.06)),
            ],
            eject,
            lambda: [
                m.Transform(soil, pit(0, 0.05, 3, 0.77, 0.27)),
                *[m.FadeIn(ring(x, 0.32, 0.24, A, 3)) for x in [-3, 3]],
            ],
        ]
    left = pit(-3, 0.46, 1.62, d["depth"])
    right = pit(3, 0.46, 1.62, d["depth"])
    if i == 3:
        rain = g(
            *(
                line((x, 1.47), (x - 0.25, 0.97), B, 3)
                for x in np.linspace(-5.25, -0.72, 14)
            )
        )
        return g(left, right, txt("地球", -3, 1.93, A), txt("月球", 3, 1.93, V)), [
            show(*(dash((x - 2.64, 0.46), (x + 2.64, 0.46), L, 2) for x in [-3, 3])),
            lambda: [
                m.FadeIn(rain, shift=p(-0.2, -0.36)),
                m.Transform(left, pit(-3, 0.46, 1.62, 0.53, 0.08)),
            ],
            lambda: [
                m.FadeOut(rain),
                m.Transform(left, pit(-3, 0.46, 1.62, 0.10, 0.03)),
            ],
            trace(pit(3, 0.46, 1.62, d["depth"], 0.23, A)),
        ]
    rock = planet(5.46, 1.91, 0.15, "mars")
    marker = ring(4.62, 0.69, 0.39, G, 3)
    return g(left, right, txt("熔岩覆盖", -3, 1.92, V), txt("后续撞击", 3, 1.92, V)), [
        show(
            poly(
                [(-5.69, 0.86), (-0.31, 0.86), (-0.31, -0.57), (-5.69, -0.57)],
                "#B45136",
                opacity=0.79,
            ),
            line((-5.69, 0.86), (-0.31, 0.86), G, 4),
        ),
        show(marker),
        lambda: [m.FadeOut(marker), m.FadeIn(rock, shift=p(-0.72, -1.03))],
        lambda: [m.FadeOut(rock), m.Transform(right, overprint())],
    ]


def poster(wide):
    return g(
        lunar_globe(0, 0, 2.35, 0.77, 0.24, n=780),
        ring(0.89, -0.46, 0.62, G, 4),
        line((1.34, -0.91), (2.06, -1.63), G, 5),
    )


def overprint():
    t = np.linspace(-1.65, 1.65, 101)
    z = (
        0.46
        + 0.23 * np.exp(-(((abs(t) - 1) / 0.17) ** 2))
        - 0.77 * np.maximum(0, 1 - t**2) ** 1.45
    )
    u = (t - 1) / 0.31
    z += (
        0.11 * np.exp(-(((abs(u) - 1) / 0.25) ** 2))
        - 0.53 * np.maximum(0, 1 - u**2) ** 1.45
    )
    return polyline(list(zip(3 + 1.62 * t, z)), A, 5)

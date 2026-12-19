import json, math
from pathlib import Path
import numpy as np
import manimgx as m
from components.classroom import text
from components.guided import guided_steps
from components.astronomy import rim_stars, blank_stars
from components.drawing import p, line, dash, disc, ring, arrow, polyline
from components.optics import arc
from components.orbital_art import relief_earth
from components.planet_art import planet_surface as planet
from components.solar_art import photosphere as sun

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


def el(x, y, rx, ry, c=L, w=2):
    return m.Ellipse(
        width=2 * rx, height=2 * ry, stroke_color=c, stroke_width=w
    ).move_to(p(x, y))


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


NOTE = "侧视示意 · 非等比"


def axis(x, y, a, r):
    u = pi / 2 - rad(a)
    return g(
        line(at(x, y, r, u + pi), at(x, y, r, u), W, 4),
        disc(*at(x, y, r, u), G, 0.092),
        disc(*at(x, y, r, u + pi), A, 0.092),
    )


def ice(x, y, r, a=97.77):
    return planet(x, y, r, "uranus").rotate(-rad(a))


def diagram(i, d):
    a = d["uranus"]
    b = d["earth"]
    y = 0.45
    if i in [1, 2]:
        x1, x2 = -3, 3
        e = axis(x1, y, 0, 1.27)
        u = axis(x2, y, 0, 1.27)
        axes = g(
            earth(-3, y, 0.89),
            ice(3, y, 0.89, a if i == 1 else 0),
            txt("地球", -4.85, 1.84, B),
            txt("天王星", 4.84, 1.84, A),
        )
        ref = g(*(dash((x - 2.61, y), (x + 2.61, y), L, 3) for x in [-3, 3]))
        if i == 1:
            return axes, [
                show(
                    el(-3, y, 0.90, 0.16, G, 3).rotate(-rad(b)),
                    el(3, y, 0.90, 0.16, G, 3).rotate(-rad(a)),
                ),
                show(axis(-3, y, b, 1.42), axis(3, y, a, 1.42)),
                show(
                    *(
                        ring(*at(x, y, 1.42, pi / 2 - rad(v)), 0.18, G, 2)
                        for x, v in [(-3, b), (3, a)]
                    )
                ),
                show(ref),
            ]
        axes.add(ref, e, u)

        def tilt(x, obj, start, end):
            return lambda: [
                m.Rotate(obj, angle=-rad(end - start), about_point=p(x, y)),
                m.Create(arc(x, y, 1.12, rad(90 - start), rad(90 - end), G, 4)),
                m.FadeIn(txt(f"{end:g}°", x + 1.76, 1.22, G)),
            ]

        return axes, [
            show(*(dash((x, y - 1.42), (x, y + 1.69), V, 2) for x in [-3, 3])),
            tilt(-3, e, 0, b),
            tilt(3, u, 0, 90),
            lambda: [
                m.Rotate(u, angle=-rad(a - 90), about_point=p(3, y)),
                m.Create(arc(3, y, 1.12, 0, rad(90 - a), A, 6)),
                m.FadeIn(txt("≈ 98°", 4.84, -0.46, A)),
            ],
        ]
    if i == 3:
        z = 4.09
        return g(
            sun(0, y, 0.69), *(g(ice(x, y, 0.8), axis(x, y, a, 1.23)) for x in [-z, z])
        ), [
            show(ring(*at(-z, y, 1.23, pi / 2 - rad(a)), 0.19, G, 3)),
            show(*(arrow((x - 1, 1.98), (x + 1, 1.71), W, 3) for x in [-z, z])),
            trace(
                polyline(
                    [
                        (z * math.cos(t), y - 1.36 * math.sin(t))
                        for t in np.linspace(pi, 0, 90)
                    ],
                    V,
                    4,
                )
            ),
            show(ring(*at(z, y, 1.23, pi * 1.5 - rad(a)), 0.2, A, 3)),
        ]
    c = (2.83, y)
    pole = at(*c, 1.18, pi * 1.5 - rad(a))
    track = el(*c, 1.18, 0.23, B, 3).rotate(-rad(a))
    dot = disc(*at(*c, 1.18, -rad(a)), G, 0.087)

    def spin(o, f):
        t = tau * f
        u = rad(-a)
        o.move_to(
            p(
                c[0]
                + 1.18 * math.cos(t) * math.cos(u)
                - 0.23 * math.sin(t) * math.sin(u),
                c[1]
                + 1.18 * math.cos(t) * math.sin(u)
                + 0.23 * math.sin(t) * math.cos(u),
            )
        )

    return g(
        sun(-3.8, y, 0.89),
        ice(*c, 1.18),
        axis(*c, a, 1.64),
        track,
        dot,
        disc(*pole, A, 0.085),
    ), [
        trace(arrow((-2.8, y), (-0.19, y), G, 4)),
        lambda: [m.UpdateFromAlphaFunc(dot, spin, rate_func=m.linear)],
        show(ring(*pole, 0.24, A, 3)),
        trace(arrow((-0.15, y), pole, G, 4)),
    ]


def poster(wide):
    return g(
        ice(0, 0, 1.96),
        axis(0, 0, 97.77, 3.14),
        *(el(0, 0, r, 0.24 * r, B, 3).rotate(-rad(97.77)) for r in [2.31, 2.51, 2.64]),
    )

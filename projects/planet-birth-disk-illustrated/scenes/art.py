import json, math
from pathlib import Path
import numpy as np
import manimgx as m
from components.classroom import text
from components.guided import guided_steps
from components.astronomy import rim_stars, blank_stars
from components.drawing import p, line, dash, disc, arrow, polyline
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


NOTE = "示意 · 时间压缩"


def dust(rx, ry):
    rng = np.random.default_rng(31)
    return m.VGroup(
        *(
            disc(rx * a, 0.5 + ry * b, c, r)
            for (a, b), c, r in zip(
                rng.normal(0, 0.43, (180, 2)).clip(-1, 1),
                [B, V, W, G, L] * 36,
                rng.uniform(0.012, 0.048, 180),
            )
        )
    )


def diagram(i, d):
    y = 0.5
    if i == 2:
        cloud = dust(5.6, 1.58)
        return g(cloud), [
            show(dust(3.2, 1)),
            lambda: [m.Transform(cloud, dust(3.9, 1.18))],
            trace(arc_path()),
            show(sun(0, y, 0.64)),
        ]
    if i == 3:
        cloud = dust(4.9, 1.49)
        rays = g(
            *(
                arrow((x, y + 1.35 * b), (x, y + 0.12 * b), A, 3)
                for x in (-2.8, 2.8)
                for b in (-1, 1)
            )
        )
        return g(cloud, sun(0, y, 0.47), dash((-5, y), (5, y), L)), [
            show(rays),
            lambda: [m.FadeOut(rays), m.Transform(cloud, dust(4.9, 0.89))],
            trace(
                *(
                    arrow((x, y + 0.39 * b), (x + 0.48, y + 1.47 * b), G, 3)
                    for x in (-1.4, 1.4)
                    for b in (-1, 1)
                )
            ),
            lambda: [m.Transform(cloud, dust(4.9, 0.25)), m.Create(arc_path())],
        ]
    radii = d["radii"]
    q = 0.26 if i == 1 else 0.07
    tracks = [el(0, y, r, r * q, B, 2.4).set_z_index(-1) for r in radii]
    starts = [0.4, 2.9, 5.3]

    def loc(r, t, q):
        return p(r * math.cos(t), y + r * q * math.sin(t))

    bodies = [
        planet(*loc(r, t, q)[:2], a, k)
        for r, t, a, k in zip(
            radii, starts, [0.16, 0.27, 0.23], ["mars", "jupiter", "uranus"]
        )
    ]

    def run():
        return [
            m.UpdateFromAlphaFunc(
                z,
                lambda ob, f, r=r, t=t: ob.move_to(
                    loc(r, t + 1.9 * f * (1.9 / r) ** 1.5, q)
                ),
                rate_func=m.linear,
            )
            for z, r, t in zip(bodies, radii, starts)
        ]

    ref = dash((-5.8, y), (5.8, y), G, 2).set_z_index(-1)
    if i == 1:
        return g(sun(0, y, 0.44).set_z_index(2), *[z.set_z_index(3) for z in bodies]), [
            trace(*tracks),
            run,
            lambda: (
                [
                    m.Transform(z, el(0, y, r, r * 0.035, B, 2.4).set_z_index(-1))
                    for z, r in zip(tracks, radii)
                ]
                + [
                    z.animate.move_to(loc(r, t + 1.9 * (1.9 / r) ** 1.5, 0.035))
                    for z, r, t in zip(bodies, radii, starts)
                ]
            ),
            trace(ref),
        ]
    return g(dust(5.4, 0.28), *tracks, sun(0, y, 0.52).set_z_index(2)), [
        show(*bodies),
        run,
        trace(ref),
        lambda: [
            m.Rotate(tracks[2], angle=0.13, about_point=p(0, y)),
            m.Rotate(bodies[2], angle=0.13, about_point=p(0, y)),
        ],
    ]


def arc_path():
    return polyline(
        [
            (4.42 * math.cos(t), 0.5 + 0.63 * math.sin(t))
            for t in np.linspace(0.3, 5.85, 100)
        ],
        A,
        4,
    )


def poster(wide):
    q = 0.37 if wide else 0.59
    return g(
        *(el(0, 0, r, r * q, B, 3) for r in (1.6, 2.6, 3.7)),
        sun(0, 0, 0.93),
        *(
            planet(r * math.cos(t), q * r * math.sin(t), a, c)
            for r, t, a, c in [
                (1.6, 0.34, 0.27, "mars"),
                (2.6, 2.9, 0.48, "uranus"),
                (3.7, 5.45, 0.65, "jupiter"),
            ]
        ),
    ).rotate(0.23)

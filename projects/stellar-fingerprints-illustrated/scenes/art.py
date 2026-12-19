import json, math
from pathlib import Path
import manimgx as m
from components.classroom import text
from components.guided import guided_steps
from components.astronomy import rim_stars, blank_stars
from components.drawing import p, line, dash, disc, ring, panel, arrow, poly, plate
from components.solar_art import photosphere as sun
from components.spectrum import visible_band as band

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


NOTE = "模拟光谱 · 波长线性"


def markers(x, y, w, lines):
    return g(
        *(
            line(
                (x + w * (n - 550) / 300, y - 0.29),
                (x + w * (n - 550) / 300, y + 0.29),
                "#050B17",
                5,
            )
            for n in lines
        )
    )


def diagram(i, d):
    lines = d["hydrogen_nm"]
    if i == 1:
        return g(
            sun(-4.82, 0.52, 0.85),
            *(plate(-2.94, y, 0.15, 1.08, L) for y in [-0.15, 1.19]),
        ), [
            trace(line((-3.93, 0.52), (-2.75, 0.52), W, 5)),
            show(
                band(1.78, 0.52, 7.27, 0.61),
                poly([(-2.8, 0.52), (-1.86, 0.22), (-1.86, 0.82)], W, opacity=0.4),
            ),
            show(markers(1.78, 0.52, 7.27, lines)),
            trace(
                *(
                    arrow((x, 1.75), (x, 0.94), G, 3)
                    for x in [1.78 + 7.27 * (n - 550) / 300 for n in lines]
                )
            ),
        ]
    if i == 2:
        y = 0.54
        return g(
            sun(-4.89, y, 1.08),
            panel(0, y, 2.12, 3.07, "#1B2D50", L, 0.83),
            txt("较冷的气体", 0, 1.77, V),
        ), [
            trace(
                *(
                    line((-3.94, y + v), (-0.14, y + v), c, 4)
                    for v, c in [(-0.68, B), (0, G), (0.68, A)]
                )
            ),
            show(ring(0, y, 0.27, G, 3), disc(0, y, W, 0.11)),
            trace(
                *(
                    arrow((0.12, y + v), (5.12, y + v), c, 4)
                    for v, c in [(-0.68, B), (0.68, A)]
                )
            ),
            trace(*(arrow((0.25, y), (2.18, y + v), G, 3) for v in [-1.53, 1.48])),
        ]

    def x(n):
        return (n - 550) / 30

    def guide(n):
        return dash((x(n), -0.12), (x(n), 0.94), W, 3, length=0.066)

    def strip(values):
        return band(0, -0.37, 10, 0.51, values, emission=True)

    name = txt("氢" if i == 3 else "假设", -5.59, -0.37)
    base = g(
        band(0, 1.18, 10, 0.51, lines),
        txt("恒星", -5.61, 1.18),
        name,
        plate(0, -0.37, 10.05, 0.55, L),
    )
    scale = g(
        line((-5, 1.61), (5, 1.61), L, 2),
        *(
            g(line((x(n), 1.61), (x(n), 1.72), W, 2), txt(str(n), x(n), 1.96, V, 22))
            for n in range(400, 701, 50)
        ),
        txt("纳米", 5.74, 1.96, V, 21),
    )
    if i == 3:
        return base, [
            show(scale),
            show(strip(lines)),
            show(guide(lines[2]), txt("656.3 nm", x(lines[2]), -0.98, G)),
            show(*(g(guide(n), txt(f"{n:.1f} nm", x(n), -0.98, A)) for n in lines[:2])),
        ]
    foil = strip(d["foil_nm"])
    offsets = g(
        *(
            line((x(n), 0.90), (x(k), -0.1), G, 3)
            for n, k in zip(lines[:2], d["foil_nm"])
        )
    )
    return g(base, scale), [
        show(foil),
        show(guide(lines[2]), offsets),
        show(ring(x(lines[2]), 0.40, 0.25, G, 3)),
        lambda: [
            m.Transform(name, txt("氢", -5.59, -0.37)),
            m.FadeOut(foil),
            m.FadeOut(offsets),
            m.FadeIn(strip(lines)),
            m.FadeIn(g(*(guide(n) for n in lines[:2]))),
            m.FadeIn(txt("换回氢谱线", 0, -1.02, A)),
        ],
    ]


def poster(wide):
    lines = [434, 486.1, 656.3]
    return g(
        sun(-2.76, 0.61, 1.24),
        poly([(-1.44, 0.61), (-0.93, 1.07), (-0.93, 0.15)], W, opacity=0.59),
        band(1.73, 0.61, 5.38, 0.92, lines),
        band(1.73, -0.86, 5.38, 0.61, lines, emission=True),
        *(
            dash(
                (1.73 + 5.38 * (n - 550) / 300, -0.53),
                (1.73 + 5.38 * (n - 550) / 300, 0.14),
                W,
                2,
            )
            for n in lines
        ),
    ).rotate(0.20 if wide else -0.49)

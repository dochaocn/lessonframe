import json, math
from pathlib import Path
import manimgx as m
from components.classroom import text
from components.guided import guided_steps
from components.astronomy import rim_stars, blank_stars
from components.drawing import p, line, disc, ring, arrow, plate
from components.planet_art import planet_surface as planet
from components.solar_art import photosphere as sun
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


NOTE = "示意 · 天体非等比"


def jov(x, y, r):
    return planet(x, y, r, "jupiter", 0.94)


def diagram(i, d):
    y = 0.53
    dark = "#080D1C"
    if i == 1:
        sh = disc(-1.01, 0.82, dark, d["shadow_radius"])
        moon = lunar_globe(0.36, 0.82, 0.142, 0.93)
        mark = ring(-1.01, 0.82, 0.27, G, 3)
        return g(jov(0, y, 1.76), sh), [
            show(mark),
            lambda: [m.FadeOut(mark), move(sh, 0.82, 0)],
            show(moon),
            lambda: [move(sh, 0.88, 0), move(moon, 0.88, 0)],
        ]
    if i == 2:
        moon = planet(0.17, 1.76, 0.24, "mars")
        return g(sun(-4.72, y, 0.93), jov(3.85, y, 1.54), moon), [
            trace(*(arrow((-3.84, y + v), (2.47, y + v), G, 3) for v in [-0.67, 0.67])),
            lambda: [
                move(moon, 0, y - 1.76),
                m.Create(line((-3.75, y), (-0.09, y), G, 4)),
            ],
            show(plate(1.37, y, 1.98, 0.45, "#060C19"), txt("阴影", 1.32, -0.57, V)),
            show(disc(2.36, y, dark, 0.2), ring(2.36, y, 0.33, A, 3)),
        ]
    if i == 3:
        moon = lunar_globe(2.84, 0.84, 0.19, 0.93)
        view = arrow((-5.22, y), (-2.93, y), A, 4)
        return g(
            jov(3.03, y, 1.63),
            disc(2.84, 0.84, dark, 0.151),
            moon,
            planet(-2.64, y, 0.22, "mars"),
            jov(-1.01, y, 0.83),
            line((-5.38, y + 0.34), (-1.85, y + 0.34), G, 2),
            txt("观察方向", -4.43, 1.66, A),
            txt("地球视野", 4.92, -0.88, V),
        ), [
            show(view),
            lambda: [m.Rotate(view, angle=-0.43, about_point=p(-2.93, y))],
            lambda: [move(moon, 0.81, 0)],
            show(ring(2.84, 0.84, 0.34, A, 3)),
        ]
    blocker = disc(4.79, 0.55, dark, 1.03)
    return g(
        jov(-3.03, y, 1.54), disc(-3.54, 0.57, dark, 0.14), line((0, -1), (0, 2.12), L)
    ), [
        show(ring(-3.54, 0.57, 0.31, A, 3), txt("云顶", -4.94, 1.51, A)),
        show(sun(2.25, 0.55, 0.85)),
        lambda: [m.FadeIn(blocker, shift=p(-0.4, 0))],
        lambda: [move(blocker, -2.54, 0), m.FadeIn(ring(2.25, 0.55, 1.06, G, 2))],
    ]


def poster(wide):
    return g(
        jov(0, 0, 2.25),
        disc(-0.67, 0.36, "#080B15", 0.22),
        lunar_globe(-2.57, 0.72, 0.47, 0.92),
        ring(-0.67, 0.36, 0.36, G, 2),
    )

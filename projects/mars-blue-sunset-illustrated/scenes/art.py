import json, math
from pathlib import Path
import manimgx as m
from components.classroom import text
from components.guided import guided_steps
from components.astronomy import rim_stars, blank_stars
from components.drawing import p, line, dash, disc, ring, arrow, poly, plate
from components.space_view import twilight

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


NOTE = "颜色与角度示意"


def diagram(i, d):
    if i == 1:
        y = 0.4 - 0.12 * 2.56
        return g(
            *(twilight(x, 0.4, 5.55, 2.56, mars=x > 0) for x in [-3, 3]),
            txt("地球", -3, 1.99),
            txt("火星", 3, 1.99),
        ), [
            show(ring(-3, y, 0.51, W, 3)),
            show(ring(3, y, 0.51, W, 3)),
            show(*(arrow((x, y + 1.15), (x, y + 0.57), W, 3) for x in [-3, 3])),
            trace(*(arrow((x + 0.57, y), (x + 1.98, y), W, 3) for x in [-3, 3])),
        ]
    if i == 2:
        target = (2.67, -0.69)
        return g(
            plate(0, 0.55, 11, 2.52, "#192F50"),
            line((-5.5, -0.71), (5.5, -0.71), A, 5),
            txt("地面", 4.6, -0.97),
            txt("大气", -4.6, -0.25, B),
            disc(*target, W, 0.1),
        ), [
            trace(arrow((2.67, 1.82), target, W)),
            trace(arrow((-4.75, 1.82), target, G)),
            trace(
                *(
                    arrow(
                        (x, -0.69 + (2.67 - x) * 2.51 / 7.42),
                        (x - 0.23, -0.69 + (2.67 - x) * 2.51 / 7.42 + v),
                        B,
                        4,
                    )
                    for x, v in [(-2.9, -1.12), (-1, 0.84), (0.6, -0.59)]
                )
            ),
            trace(line((0.44, 0.065), target, "#FF915D", 7)),
        ]
    if i == 3:
        return g(
            poly(
                [
                    (-1.38, 0.5),
                    (-1.27, 0.79),
                    (-0.92, 0.85),
                    (-0.69, 0.66),
                    (-0.72, 0.37),
                    (-1.04, 0.24),
                    (-1.28, 0.32),
                ],
                "#DC925C",
                "#9E513B",
                3,
            ),
            txt("尘粒放大", -1, -0.26),
        ), [
            trace(arrow((-5.5, 0.53), (-1.36, 0.53), W)),
            show(dash((-0.61, 0.53), (5.6, 0.53), L, 3)),
            trace(
                *(
                    arrow((-0.64, 0.53), (5.25, 0.53 + t), B, 4)
                    for t in [-0.4, -0.19, 0.19, 0.4]
                )
            ),
            trace(
                *(
                    arrow((-0.67, 0.53), (3.68, 0.53 + t), G, 3)
                    for t in [-1.49, -1, 1, 1.49]
                )
            ),
        ]
    box = ring(0, 0.54 - 0.12 * 3.16, 0.68, W, 3)
    return g(twilight(0, 0.54, 10.73, 3.16)), [
        show(box),
        lambda: [move(box, 3.42, 0)],
        show(ring(3.42, 0.16, 0.78, G, 2)),
        show(txt("局部蓝晕", 0, 1.48), txt("暖色天空", 3.42, 1.48)),
    ]

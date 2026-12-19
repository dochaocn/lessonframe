import json, math
from pathlib import Path
import manimgx as m
from components.classroom import text
from components.guided import guided_steps
from components.astronomy import rim_stars, blank_stars
from components.drawing import p, line, dash, disc, ring, arrow, plate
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


NOTE = "忽略折射与地形"


def diagram(i, d):
    a = rad(d["latitude"])
    y = 0.51
    if i in (1, 4):
        earth0 = earth(-1.2, y, 0.90)
        sites = [at(-1.2, y, 0.9, t) for t in [a, -a]]
        pts = g(*(disc(*z, G, 0.084) for z in sites))
        horizons = g(
            *(
                line(at(*z, 1.22, t - pi / 2), at(*z, 1.22, t + pi / 2), V, 3)
                for z, t in zip(sites, [a, -a])
            )
        )
        if i == 1:
            return g(earth0), [
                show(pts, txt("北纬 40°", 2.53, 1.63), txt("南纬 40°", 2.53, -0.61)),
                trace(*(arrow((-1.2, y), at(-1.2, y, 2.07, t), A, 3) for t in [a, -a])),
                show(horizons),
                trace(
                    *(
                        arrow(at(*z, 0.37, t), at(*z, 1.6, t), G, 4)
                        for z, t in zip(sites, [a, -a])
                    )
                ),
            ]
        return g(earth0, pts, horizons), [
            show(dash((-3.79, y), (4.58, y), L), star(4.68, y, 0.11, A)),
            trace(*(arrow(z, (4.3, z[1]), A, 3) for z in sites)),
            show(txt("平行视线", 3.32, 1.73, A)),
            show(
                *(
                    g(
                        arc(*z, 0.66, 0, t, G, 4),
                        txt("50°", z[0] + 1.19, z[1] + 0.28 * b, G, 22),
                    )
                    for z, t, b in zip(sites, [-pi / 2 + a, pi / 2 - a], [-1, 1])
                )
            ),
        ]

    def ray(x, angle, r=1.59):
        return at(x, y, r, rad(angle))

    centers = [-3.77, 2.12]
    base = g(
        *(
            g(
                plate(x + 0.63, -0.29, 5.02, 1.56, "#12263A"),
                line((x - 1.88, y), (x + 3.14, y), W, 3),
                txt(name, x - 0.85, 1.82, V),
                disc(x, y, G, 0.07),
            )
            for x, name in zip(centers, ["北纬 40°", "南纬 40°"])
        )
    )
    l, r = centers
    if i == 2:
        return base, [
            show(*(txt("北", x + 2.77, 0.81) for x in centers)),
            show(arrow((l, y), ray(l, 40), B, 4), txt("40°", l + 1.02, 0.86, B)),
            show(dash((r, y), ray(r, -40), B, 4), txt("−40°", r + 1.08, 0.17, B)),
            show(ring(*ray(r, -40), 0.21, G, 3), txt("不可见", r + 2.28, -0.68, G)),
        ]
    angles = [d["latitude"] + d["polar_distance"], -d["latitude"] - d["polar_distance"]]
    stars = [star(*ray(x, t), 0.08, G) for x, t in zip(centers, angles)]

    def swing(k, delta):
        x = centers[k]
        t = angles[k]
        return lambda: [
            m.Rotate(stars[k], angle=rad(delta), about_point=p(x, y)),
            m.Create(arc(x, y, 1.59, rad(t), rad(t + delta), G, 4)),
            m.FadeIn(txt(f"{t + delta}°", x + 1.98, y + 0.71 * (1 - 2 * k), G)),
        ]

    return base, [
        show(
            *stars,
            *(dash((x, y), ray(x, t, 1.85), L) for x, t in zip(centers, [40, -40])),
        ),
        swing(0, -20),
        swing(1, 20),
        show(txt("南天极附近的星  ·  两地互换", 0, -0.95, V, 22)),
    ]


def poster(wide):
    return g(
        earth(0, 0, 1.64),
        *(
            g(
                line(at(0, 0, 1.64, t), at(0, 0, 3.35, t), A, 4),
                star(*at(0, 0, 3.35, t), 0.123, G),
            )
            for t in [0.63, -0.63]
        ),
        *(
            star(x, y, 0.067, B)
            for x, y in [
                (-2.35, 0.93),
                (-1.75, 1.84),
                (-2.74, -0.82),
                (0.45, 2.12),
                (-1.71, -1.64),
            ]
        ),
    )

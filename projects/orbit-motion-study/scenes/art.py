"""样片的星空、前后轨道和构图。"""

import math
import random

import manimgx as m
import numpy as np

from components.astronomy import stars
from components.orbital_art import (
    _at,
    _bitmap,
    _blend,
    _clamp,
    _curve,
    _egg,
    _pen,
    _rgba,
)
from styles.art import DIMENSIONAL, art_style

G = m.VGroup
CX, CY = 455, 459
ILLUSTRATED = art_style() == DIMENSIONAL


def sky(scene):
    if not ILLUSTRATED:
        bg = stars(cover=True)
        scene.add(bg)
        return bg
    rng = random.Random(13)
    x, y = np.meshgrid(
        np.linspace(0, 1, 1600, dtype="f"), np.linspace(0, 1, 900, dtype="f")
    )
    rgb = _blend(_rgba("#080d35"), _rgba("#4438ac"), _clamp(1.55 * y**2 * x + 0.3 * x))
    rgb += np.exp(-((x - 0.25) ** 2 * 9 + (y - 0.48) ** 2 * 5))[..., None] * _rgba(
        "#0e2e76"
    )
    scene.add(_bitmap(rgb, 800, 450, 1600))
    bg = G()
    for _ in range(185):
        x, y = (rng.uniform(-775, 775), rng.uniform(-425, 425))
        r = rng.uniform(0.45, 1.45)
        bg.add(_egg(x, y, r, r, "#cbe8ff", alpha=rng.uniform(0.38, 1)))
    for x, y, r in [
        (100, 235, 13),
        (705, 87, 11),
        (925, 720, 17),
        (1507, 86, 21),
        (87, 764, 7),
        (1130, 565, 6),
    ]:
        a = r * 0.14
        for i in range(18):
            bg.add(
                _egg(
                    x - 800,
                    y - 450,
                    r * 1.7 * 0.9**i,
                    r * 1.7 * 0.9**i,
                    "#a6beff",
                    alpha=0.016 + i * 0.002,
                )
            )
        bg.add(
            _curve(
                "#fff6db",
                [
                    (0, -r),
                    (a, -a, a, -a, r, 0),
                    (a, a, a, a, 0, r),
                    (-a, a, -a, a, -r, 0),
                    (-a, -a, -a, -a, 0, -r),
                ],
            ).shift(_at(x, y))
        )
    scene.add(bg)
    return bg


def path(t):
    u, v = (413 * math.cos(t), 147 * math.sin(t))
    return (u * 0.938 + v * 0.347, -u * 0.347 + v * 0.938)


def orbit(start, end):
    col = "#78fff3"
    pts = [path(t) for t in np.linspace(start, end, 321)]
    if not ILLUSTRATED:
        return _pen(pts, "#5eead4", 4).shift(_at(CX, CY))
    g = G()
    for w, a in [(24, 0.035), (16, 0.065), (9, 0.14)]:
        g.add(_pen(pts, col, w, a))
    g.add(_pen(pts, col, 5))
    g.add(_pen(pts, "#d8ffff", 1.6))
    for t in np.linspace(start, end, 73):
        x, y = path(t)
        u, v = path(t + 0.0001)
        a = math.atan2(v - y, u - x)
        l = 11 if round(t / math.pi * 72) % 6 == 0 else 4
        g.add(
            _pen(
                [(x, y), (x + math.sin(a) * l, y - math.cos(a) * l)],
                "#c1e7ff",
                1.25,
                0.78,
            )
        )
    for t in [start + 0.56, start + 2.96]:
        x, y = path(t)
        g.add(_egg(x, y, 7, 7, "#172033", col, 1.8), _egg(x, y, 3, 3, "#ffd98a"))
    return g.shift(_at(CX, CY))

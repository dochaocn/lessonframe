import math
import random
from pathlib import Path

import manimgx as m
import numpy as np
from components.classroom import watermark
from paths import bezier, disk_project, gain

BG = "#070D1C"
WHITE = "#F0F5FF"
MUTED = "#A7B7D0"
CYAN = "#62DFFF"
GOLD = "#FFCB69"
ORANGE = "#FF8438"
FONT = "PingFang SC"
ASSET = Path(__file__).resolve().parents[1] / "assets"


def p(x, y):
    return np.array([x, y, 0.0])


def tx(s, x, y, size=28, c=WHITE):
    return m.Text(s, font=FONT, font_size=size, color=c).move_to(p(x, y))


def line(a, b, c=CYAN, w=2):
    return m.Line(p(*a), p(*b), color=c, stroke_width=w)


def curve(points, c=GOLD, w=3):
    o = m.VMobject(color=c, stroke_width=w)
    o.set_points_as_corners([p(*q) for q in bezier(points)])
    return o


def dot(x, y, c=GOLD, r=0.057):
    return m.Dot(p(x, y), radius=r, color=c)


def cyl(x, y, r=1.03, boundary=CYAN):
    return m.Circle(
        radius=r, color=boundary, stroke_width=2.6, fill_color="#030509", fill_opacity=1
    ).move_to(p(x, y))


def photo(w, x, y):
    return m.ImageMobject(str(ASSET / "m87.jpg")).scale_to_fit_width(w).move_to(p(x, y))


def orbit(x, y, r, tilt, start, end, c, w, offset=0):
    o = m.VMobject(color=c, stroke_width=w)
    o.set_points_as_corners(
        [
            p(x + q[0], y + q[1] + offset)
            for a in np.linspace(start, end, 55)
            for q in [disk_project(r, a, tilt)]
        ]
    )
    return o


def disk(tilt=0.34, asym=False):
    back = m.VGroup()
    front = m.VGroup()
    for k in range(13):
        r = 1.3 + 0.109 * k
        color = ["#FFC776", "#F59848", "#E97736", "#C45424", "#963918"][min(k // 3, 4)]
        if asym:
            for i in range(24):
                a = i * math.tau / 24
                v = min(1, 0.16 + 0.34 * gain(a))
                col = "#%02x%02x%02x" % (int(255 * v), int(156 * v), int(68 * v))
                (back if i < 12 else front).add(
                    orbit(0, 0, r, tilt, a, a + math.tau / 24, col, 2.8)
                )
        else:
            back.add(orbit(0, 0, r, tilt, 0, math.pi, color, 2.2))
            front.add(orbit(0, 0, r, tilt, math.pi, math.tau, color, 2.2))
    return m.VGroup(back, cyl(0, 0, 0.93, "#563A39"), front)


def path_piece(path, t, c=GOLD):
    q = path.point_from_proportion(t)
    return m.Dot(q, color=c, radius=0.07)


class Base(m.Scene):
    idx = 0
    title = ""

    def setup_ui(self):
        self.camera.background_color = BG
        rng = random.Random(87)
        stars = m.VGroup(
            *[
                dot(
                    rng.choice((-1, 1)) * rng.uniform(6.08, 6.95),
                    rng.uniform(-2.15, 2.20),
                    rng.choice(["#243552", "#314364", "#4C6688"]),
                    rng.uniform(0.008, 0.021),
                )
                for _ in range(24)
            ]
        )
        self.add(stars)
        self.add(
            watermark(),
            tx(f"{self.idx:02d}  /  07", 6.21, 3.54, 19, MUTED),
            line((-6.75, 3.22), (6.75, 3.22), "#2B4160", 1.25),
            line((-6.75, 3.22), (-6.75 + 13.5 * self.idx / 7, 3.22), CYAN, 2),
            line((-6.75, -2.76), (6.75, -2.76), "#253655", 1),
            tx(self.title, 0, 2.80, 34),
        )
        if self.idx in (2, 3, 4, 5, 6):
            self.add(tx("教学示意 · 不按比例", 5.68, -2.50, 16, MUTED))

    def mark(self, text, pos, end, col=CYAN):
        x, y = pos
        return m.VGroup(
            tx(text, x, y, 23, col),
            line((x, y + (0.25 if end[1] > y else -0.25)), end, col, 1.45),
            dot(*end, col, 0.037),
        )

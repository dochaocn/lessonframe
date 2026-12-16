import random
from pathlib import Path

import manimgx as m
from components.black_hole import cyl, disk, orbit, path_piece
from components.drawing import p
from components.classroom import watermark
from paths import bezier

BG = "#070D1C"
WHITE = "#F0F5FF"
MUTED = "#A7B7D0"
CYAN = "#62DFFF"
GOLD = "#FFCB69"
ORANGE = "#FF8438"
FONT = "PingFang SC"
ASSET = Path(__file__).resolve().parents[1] / "assets"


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


def photo(w, x, y):
    return m.ImageMobject(str(ASSET / "m87.jpg")).scale_to_fit_width(w).move_to(p(x, y))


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

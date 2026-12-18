"""舱内释放实验 · A 版。场景为 1600 × 900 设计坐标，局部 x 右正、y 下正。"""

import math

import manimgx as m
import numpy as np

from components.astronomy import earth
from components.cabin_art import FLOOR_Y, release_rig
from components.cabin_flat import amber_ball, capsule, palm_up
from components.classroom import THEME, watermark
from components.motion import Motion, smooth
from components.orbital_art import (
    _P,
    U,
    _at,
    _curve,
    _egg,
    _pen,
    cloud_bands,
    eva_suit,
)

CY = 442
FLOOR = CY + FLOOR_Y
BALL = 370
R = 34
GOLD = "#ffd24c"
MINT = "#69f4d0"
WHITE = "#fff9eb"


def label(text, x, y, size, color=WHITE, bold=False):
    return m.Text(
        text,
        font=THEME.font,
        font_size=size,
        color=color,
        weight=m.BOLD if bold else m.NORMAL,
    ).move_to(_at(x, y))


def backdrop(scene):
    scene.add(
        m.Rectangle(
            width=1600 * U,
            height=900 * U,
            fill_color="#0a1142",
            fill_opacity=1,
            stroke_width=0,
        )
    )
    stars = m.VGroup()
    rng = np.random.default_rng(48)
    for _ in range(108):
        a, b = rng.uniform(15, 1585), rng.uniform(15, 885)
        if 90 < a < 1510 and b < 705:
            continue
        j = rng.uniform(0.9, 2.1)
        stars.add(_egg(a - 800, b - 450, j, j, "#8ea5f4"))
    for x, y, r in [
        (70, 314, 11),
        (1522, 573, 16),
        (126, 779, 7),
        (1315, 808, 10),
        (452, 736, 5),
    ]:
        a = 0.16 * r
        stars.add(
            _curve(
                WHITE,
                [
                    (0, -r),
                    (a, -a, a, -a, r, 0),
                    (a, a, a, a, 0, r),
                    (-a, a, -a, a, -r, 0),
                    (-a, -a, -a, -a, 0, -r),
                ],
            ).shift(_at(x, y))
        )
    scene.add(
        stars,
        watermark(),
        label("舱内视角 · 示意", 1360, 60, 21, "#c1baff"),
        label("为什么空间站里的宇航员会失重？", 800, 122, 42, WHITE, True),
        _pen([(-694, -278), (694, -278)], "#506396", 1.5),
        _pen([(-694, -278), (-594, -278)], "#b7aaff", 4),
    )


def rig():
    suit = eva_suit(flat=True)
    arm = suit[1]

    # The extended arm crosses the light suit as the astronaut releases the ball.
    arm[1][0].set_stroke("#16295e", width=2.1, opacity=1)
    palm = palm_up()
    palm[0].set_stroke("#16295e", width=2.1, opacity=1)
    return release_rig(suit, palm, (800, BALL + R))


class Release(m.Scene):
    def construct(self):
        motion = Motion("release")
        seconds, phase = motion.seconds, motion.phase
        backdrop(self)
        self.add(capsule().shift(_at(800, CY)))
        port = _at(351, CY - 14)
        globe = earth(0, 0, 60 * U).shift(port)
        halo, ocean, *continents = globe
        halo.set_stroke(width=0)
        ocean.set_stroke(width=0).set_fill("#1958db", opacity=1)
        for region in continents:
            region.set_fill("#43e7c0", opacity=1).set_stroke(width=0)
        clouds = cloud_bands(flat=True).scale(0.193, about_point=m.ORIGIN).shift(port)
        actor, pose = rig()
        orb = amber_ball(R).shift(_at(800, BALL))
        self.add(globe, clouds, actor, orb)
        # Dimension line is built from its actual endpoints, in the fixed cabin frame.
        start = _at(800, BALL + R)
        cap = _pen([(-14, 0), (14, 0)], GOLD, 3.7)
        top = cap.copy().shift(start)
        bottom = cap.copy().shift(start)
        line = _pen([(0, 0), (0, 1)], GOLD, 3.2)
        gap = m.VGroup(top, bottom, line)
        floor_tag = label("舱底", 877, FLOOR - 37, 27, MINT)
        note = label("间距几乎不变", 967, 493, 29, GOLD, True)
        self.add(gap, floor_tag, note)

        def frame(_, alpha):
            t = seconds * alpha
            pose(t, phase("let_go", t))
            clouds.move_to(port + _P(1.7 * math.sin(0.4 * t), 1.2 * math.cos(0.45 * t)))
            f = smooth(phase("gap", t))
            clear = 1 - smooth(phase("focus", t))
            end = _at(800, BALL + R + (FLOOR - BALL - R) * f)
            bottom.move_to(end)
            line.set_points(np.linspace(start, end, 4))
            gap.set_opacity(clear * min(1, f * 7))
            floor_tag.set_opacity(clear * smooth(phase("gap", t) * 1.6 - 0.6))
            note.set_opacity(clear * smooth(phase("mark", t)))

        frame(actor, 0)
        self.play(
            m.UpdateFromAlphaFunc(actor, frame, rate_func=m.linear), run_time=seconds
        )

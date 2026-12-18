"""舱内释放实验。场景为 1600 × 900 设计坐标，局部 x 右正、y 下正。"""

import math

import manimgx as m
import numpy as np

from components.astronomy import stars as local_stars
from components.cabin import FLOOR as LOCAL_FLOOR
from components.cabin import inside
from components.cabin_art import FLOOR_Y, gold_ball, lab_shell, open_glove, release_rig
from components.classroom import THEME, watermark
from components.motion import Motion, smooth
from components.orbital_art import (
    _P,
    U,
    _at,
    _bitmap,
    _blend,
    _clamp,
    _egg,
    _pen,
    _rgba,
    cloud_bands,
    eva_suit,
    relief_earth,
)
from styles.art import DIMENSIONAL, art_style

CY = 442
BALL = 370
R = 34
ILLUSTRATED = art_style() == DIMENSIONAL
GOLD, MINT, WHITE = (
    ("#ffda65", "#75fff0", "#f2f7ff")
    if ILLUSTRATED
    else (THEME.accent, THEME.primary, THEME.ink)
)


def label(text, x, y, size, color=WHITE, bold=False):
    return m.Text(
        text,
        font=THEME.font,
        font_size=size,
        color=color,
        weight=m.BOLD if bold else m.NORMAL,
    ).move_to(_at(x, y))


def illustrated_sky(scene):
    x, y = np.meshgrid(
        np.linspace(0, 1, 1600, dtype="f"), np.linspace(0, 1, 900, dtype="f")
    )
    rgb = _blend(_rgba("#080f29"), _rgba("#302d79"), _clamp(y**2 * (0.4 + x)))
    rgb += np.exp(-((x - 0.27) ** 2 * 7 + (y - 0.4) ** 2 * 4))[..., None] * _rgba(
        "#0a1d4b"
    )
    scene.add(_bitmap(rgb, 800, 450, 1600))
    stars = m.VGroup()
    rng = np.random.default_rng(48)
    for _ in range(174):
        a, b = rng.uniform(15, 1585), rng.uniform(15, 885)
        if 90 < a < 1510 and b < 705:
            continue
        j = rng.uniform(0.52, 1.65)
        stars.add(
            _egg(a - 800, b - 450, j, j, "#c1e2ff", alpha=rng.uniform(0.35, 0.85))
        )
    scene.add(stars)


def backdrop(scene):
    if ILLUSTRATED:
        illustrated_sky(scene)
    else:
        scene.add(local_stars())
    scene.add(
        watermark(),
        label("舱内视角 · 示意", 1360, 60, 21, "#c1baff"),
        label("为什么空间站里的宇航员会失重？", 800, 122, 42, WHITE, True),
        _pen([(-694, -278), (694, -278)], "#506396", 1.5),
        _pen([(-694, -278), (-594, -278)], "#b7aaff", 4),
    )


def local_cabin(scene):
    room, actor, arm, orb, pivot = inside()
    scene.add(room, actor, arm, orb)
    original = arm.copy()

    def pose(t, phase):
        arm.become(original.copy().rotate(-0.95 * smooth(phase), about_point=pivot))

    return actor, pose, orb.get_bottom(), 450 - LOCAL_FLOOR / U


def illustrated_cabin(scene):
    scene.add(lab_shell().shift(_at(800, CY)))
    port = _at(351, CY - 14)
    globe = relief_earth(480).scale(0.193, about_point=m.ORIGIN).shift(port)
    clouds = cloud_bands().scale(0.193, about_point=m.ORIGIN).shift(port)
    suit = eva_suit()
    suit[6].add(_egg(-63, -195, 8, 8, ["#fffda5", "#ff981b"], alpha=0.84))
    actor, move = release_rig(suit, open_glove(), (800, BALL + R))
    orb = gold_ball(R).shift(_at(800, BALL))
    scene.add(globe, clouds, actor, orb)

    def pose(t, phase):
        move(t, phase)
        clouds.move_to(port + _P(1.7 * math.sin(0.4 * t), 1.2 * math.cos(0.45 * t)))

    return actor, pose, _at(800, BALL + R), CY + FLOOR_Y


class Release(m.Scene):
    def construct(self):
        motion = Motion("release")
        seconds, phase = motion.seconds, motion.phase
        backdrop(self)
        build_cabin = illustrated_cabin if ILLUSTRATED else local_cabin
        actor, pose, start, floor = build_cabin(self)
        # 两套造型共用同一个测距过程，端点取自各自的球底和舱底。
        finish = _at(800, floor)
        cap = _pen([(-14, 0), (14, 0)], GOLD, 3.7)
        top = cap.copy().shift(start)
        bottom = cap.copy().shift(start)
        line = _pen([(0, 0), (0, 1)], GOLD, 3.2)
        gap = m.VGroup(top, bottom, line)
        floor_tag = label("舱底", 877, floor - 37, 27, MINT)
        note = label("间距几乎不变", 967, 493, 29, GOLD, True)
        self.add(gap, floor_tag, note)

        def frame(_, alpha):
            t = seconds * alpha
            pose(t, phase("let_go", t))
            f = smooth(phase("gap", t))
            clear = 1 - smooth(phase("focus", t))
            end = start + (finish - start) * f
            bottom.move_to(end)
            line.set_points(np.linspace(start, end, 4))
            gap.set_opacity(clear * min(1, f * 7))
            floor_tag.set_opacity(clear * smooth(phase("gap", t) * 1.6 - 0.6))
            note.set_opacity(clear * smooth(phase("mark", t)))

        frame(actor, 0)
        self.play(
            m.UpdateFromAlphaFunc(actor, frame, rate_func=m.linear), run_time=seconds
        )

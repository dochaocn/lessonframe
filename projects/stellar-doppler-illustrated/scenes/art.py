"""太空篇第二季首集。固定线性标尺，只移动恒星的暗线。"""

import json
import math
from pathlib import Path

import manimgx as m

from components.astronomy import rim_stars
from components.classroom import text
from components.drawing import arrow, dash, dot, line, p, plate, polyline
from components.guided import guided_steps
from components.solar_art import photosphere
from components.spectrum import visible_band

ROOT = Path(__file__).resolve().parents[1]
WHITE, CYAN, GOLD = "#FFF6E6", "#69E8E3", "#FFC266"
MUTED, RULE, INK = "#B3C6EA", "#536C96", "#040919"
BLUE, RED = "#85BEFF", "#FF927A"
G = m.Group


def label(s, x, y, color=WHITE, size=26):
    return text(s, size=size, color=color).move_to(p(x, y))


def appear(*items):
    return lambda: [m.FadeIn(o) for o in items]


def teach(scene, index):
    sc = json.loads((ROOT / "storyboard.json").read_text())["scenes"][index - 1]
    title = (
        json.loads((ROOT / "project.json").read_text())["title"]
        if index == 1
        else sc["title"]
    )
    heading = label(title, 0, 2.97, WHITE, 42)
    heading.width = min(heading.width, 11.65)
    data = sc["parameters"]
    base, actions = [compare, waves, measure, compare][index - 1](data, index)
    note = "波峰间距示意" if index == 2 else "模拟光谱 · 偏移放大"
    field = G(
        rim_stars(),
        line((-6, 2.36), (6, 2.36), RULE, 1.3),
        line((-6, 2.36), (-5, 2.36), CYAN, 5),
        label(note, 4.66, 3.50, MUTED, 19),
        base,
    )
    cues = [
        label(s, 0, -1.72, GOLD if j == len(actions) - 1 else CYAN, 30)
        for j, s in enumerate(data["cues"])
    ]
    if index == 2:
        # 方向箭头跟随本镜提示一起移除，换向时不残留上一镜的方向。
        cues[1] = G(
            cues[1],
            arrow((-4.55, -0.78), (-2.43, -0.78), BLUE, 5),
            label("靠近", -3.51, -1.17, BLUE, 23),
        )
        cues[2] = G(
            cues[2],
            arrow((-3.88, -0.78), (-5.80, -0.78), RED, 5),
            label("远离", -4.84, -1.17, RED, 23),
        )
    guided_steps(
        scene,
        heading,
        field,
        cues,
        actions,
        [s["narration"][0]["text"] for s in sc["shots"]],
    )


def x(nm):
    return 0.96 + (nm - 550) * 9.6 / 300


def ruler():
    ticks = [
        G(
            line((x(n), 1.56), (x(n), 1.68), MUTED, 2),
            label(str(n), x(n), 1.94, MUTED, 21),
        )
        for n in range(400, 701, 50)
    ]
    return G(
        label("波长 / 纳米", -5.03, 1.94, MUTED, 21),
        line((x(400), 1.56), (x(700), 1.56), RULE, 2),
        *ticks,
    )


def rails():
    return G(
        visible_band(0.96, 1.07, 9.6, 0.52),
        visible_band(0.96, -0.30, 9.6, 0.52),
        label("实验室", -5.03, 1.07),
        label("恒星", -5.03, -0.30),
        photosphere(-4.31, -0.30, 0.22),
    )


def dark(nm, y):
    return plate(x(nm), y, 0.089, 0.525, INK)


def guides(rest):
    return G(
        *(dash((x(n), 0.80), (x(n), -0.60), WHITE, 2.5, length=0.065) for n in rest)
    )


def compare(data, index):
    rest = data["rest_nm"]
    top = [dark(n, 1.07) for n in rest]
    moving = [dark(n, -0.30) for n in rest]
    base = G(rails(), *top, *moving)
    ticks, refs = ruler(), guides(rest)
    red, blue = data["red_factor"], data["blue_factor"]

    def shift(factor):
        return [
            m.Transform(mark, dark(n * factor, -0.30)) for mark, n in zip(moving, rest)
        ]

    if index == 1:
        red_tag = label("偏向长波端", 1, -1.03, RED)
        arrows = G(*(arrow((x(n), 0.35), (x(n * red), 0.35), GOLD, 4) for n in rest))
        return base, [
            lambda: shift(red),
            appear(ticks),
            appear(refs, arrows, red_tag),
            lambda: (
                shift(blue)
                + [
                    m.Succession(
                        m.AnimationGroup(
                            m.FadeOut(arrows), m.FadeOut(red_tag), run_time=0.5
                        ),
                        m.Wait(1.1),
                        m.FadeIn(label("偏向短波端", 1, -1.03, BLUE)),
                    )
                ]
            ),
        ]

    flags = G(*(dot(x(n * blue), -0.80, WHITE, 0.062) for n in rest))
    reveal = G(
        *(arrow((x(n), 0.35), (x(n * blue), 0.35), BLUE, 4) for n in rest),
        arrow((-5.52, -0.99), (-4.55, -0.99), CYAN, 4),
        label("朝向我们", -3.73, -1.09, CYAN, 21),
    )
    start, end, foot = (-3.95, -0.64), (1.45, 1.61), (1.45, -0.64)
    velocity = G(
        photosphere(-4.75, -0.64, 0.65),
        dash(foot, (4.40, -0.64), MUTED),
        label("观测者", 5.18, -0.64, MUTED),
        arrow(start, end, GOLD, 6),
        label("实际速度", -1.55, 1.20, GOLD),
        arrow(start, foot, CYAN, 6),
        label("视向分量", -1.26, -1.09, CYAN),
        arrow(foot, end, MUTED, 4),
        label("横向分量", 2.62, 0.48, MUTED, 23),
    )
    return G(base, ticks), [
        appear(refs),
        lambda: shift(blue),
        appear(flags),
        lambda: [m.FadeOut(flags), m.FadeIn(reveal)],
        lambda: [
            m.Succession(
                m.AnimationGroup(*(m.FadeOut(z) for z in [base, ticks, refs, reveal])),
                m.FadeIn(velocity),
            )
        ],
    ]


def waves(data, index):
    # 三种状态均固定最右端波峰，过渡只用于比较相邻波峰的距离。
    end, y = 3.91, 0.34

    def state(period, color):
        start = end - 4 * period
        points = [
            (start + k * period / 64, y + 0.44 * math.cos(math.tau * k / 64))
            for k in range(257)
        ]
        left, right = end - 2 * period, end - period
        return (
            photosphere(start - 0.84, y, 0.63),
            polyline(points, color, 5),
            m.VGroup(
                line((left, 1.23), (right, 1.23), color, 4),
                *(line((a, 0.91), (a, 1.36), color, 3) for a in [left, right]),
                *(dot(a, y + 0.44, color, 0.075) for a in [left, right]),
            ),
        )

    sun, curve, span = state(1.76, WHITE)
    base = G(
        sun,
        curve,
        arrow((4.15, y), (4.93, y), MUTED, 4),
        label("我们", 5.48, y, WHITE),
        label("光的传播方向", 4.57, 1.85, MUTED, 21),
        arrow((3.47, 1.51), (5.65, 1.51), MUTED, 3),
    )

    def change(period, color):
        target, new_curve, new_span = state(period, color)
        return [
            sun.animate.move_to(target.get_center()),
            m.Transform(curve, new_curve),
            m.Transform(span, new_span),
        ]

    return base, [
        appear(span),
        lambda: change(1.38, BLUE),
        lambda: change(2.07, RED),
        appear(
            label("短波 · 蓝移", -0.87, -0.94, BLUE),
            label("长波 · 红移", 2.36, -0.94, RED),
        ),
    ]


def measure(data, index):
    rest = data["rest_nm"][1:]
    obs = [round(n * data["red_factor"]) for n in rest]
    base = G(
        rails(), ruler(), *(dark(n, 1.07) for n in rest), *(dark(k, -0.30) for k in obs)
    )
    actions = [appear(guides(rest))]
    equations, links = [], []
    for n, k, center in zip(rest, obs, [-0.47, 3.11]):
        actions.append(
            appear(
                arrow((x(n), 0.36), (x(k), 0.36), GOLD, 4),
                label(f"{n} → {k}", x(k) + 0.86, 0.36, WHITE, 23),
            )
        )
        equations.append(
            label(f"{k - n} ÷ {n} = {(k - n) * 100 / n:.0f}%", center, -1.03, GOLD, 29)
        )
        links.append(line((center, -0.77), (x(k), -0.58), CYAN, 2))
    return base, actions + [appear(*equations), appear(*links)]

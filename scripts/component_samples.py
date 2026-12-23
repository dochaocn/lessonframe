"""组件图鉴的静态样例。由 ManimGX 加载，每次只构建选中的图形。"""

import math
import os

import manimgx as m

from components import orbital_art, cabin_art, cabin_flat
from components import lunar_art
from components import solar_art
from components import planet_art, space_view, spectrum
from components import galaxy_art
from components import comet_art
from components import reentry_capsule
from components import astronomy as space
from components import black_hole as bh
from components import buoyancy as boat
from components import cabin, curves, optics, physics
from components import classroom as ui
from components import drawing as draw
from components.cover import frames, heading
from components.fractions import strip
from styles.art import DIMENSIONAL

MINT, GOLD, WHITE = ui.THEME.primary, ui.THEME.accent, ui.THEME.ink


def trajectories():
    paths = [
        space.launch(0, 0, 1.55, 2.04, speed, color)[0]
        for speed, color in [(1, MINT), (0.9, GOLD), (0.7, "#FF815F")]
    ]
    return m.VGroup(space.earth(0, 0, 1.55), *paths, space.satellite(0, 2.04, 0.88))


def droplet():
    entry, bounce, exit_point, direction = optics.ray(1.333)
    points = [(-2, entry[1]), entry, bounce, exit_point, exit_point + 0.85 * direction]
    return m.VGroup(
        draw.disc(0, 0, "#193C66", 1),
        draw.ring(0, 0, 1, "#92CFFF", 4),
        draw.polyline(points, GOLD, 6),
        *(draw.dot(*pt, WHITE, 0.038) for pt in points[1:4]),
    )


def paper():
    rows = m.VGroup()
    for n, y in [(2, 0.9), (4, -0.9)]:
        base, cuts, fill = strip(-1, y, n)
        rows.add(base, fill, cuts, ui.formula(r"\frac{1}{" + str(n) + "}").move_to(draw.p(5, y)))
    return rows


def balance():
    return m.VGroup(
        boat.block(0, 0),
        physics.force_arrow([0, 0.55, 0], m.UP, 4, 0.33, "浮力"),
        physics.force_arrow([0, -0.42, 0], m.DOWN, 4, 0.33, "重力", color=GOLD),
    )


def clock():
    face, hand = bh.clock(0, 0, MINT)
    return m.VGroup(face, hand.rotate(-math.pi / 3, about_point=m.ORIGIN))


def bezier_sample():
    points = [(-3, -1.3), (-1.5, 2.4), (0.4, -2.6), (3, 1.4)]
    return m.VGroup(
        draw.polyline(points, ui.THEME.muted, 2),
        draw.polyline(curves.bezier(points), MINT, 8),
        *(draw.dot(*point, GOLD, 0.11) for point in points),
    )


def diagram():
    return m.VGroup(
        draw.panel(0, 0, 7, 3.5),
        draw.dash((-2.4, -0.9), (2.4, -0.9)),
        draw.arrow((-2.4, -0.9), (1.7, 0.97), MINT),
        draw.bracket(2.4, -0.9, 0.97),
        draw.dot(-2.4, -0.9, GOLD, 0.1),
    )


def star_sample(field):
    # 缩略图只放大星点，保留星位和留白范围。
    for star in field:
        star.scale(7)
    return field


def path_marker():
    path = bh.orbit(0, 0, 2, 0.55, 0, math.tau, MINT, 4)
    return m.VGroup(path, bh.path_piece(path, 0.35))


def shapes():
    return m.VGroup(
        draw.plate(-2, 0, 1.6, 1.3, MINT, r=0.24, angle=0.18),
        draw.poly([(-0.8, -0.65), (0, 0.75), (0.8, -0.65)], GOLD),
        draw.rect(2, 0, 1.6, 1.3, WHITE, MINT, op=0.25, stroke=5),
    )


def capsule_sample():
    """图鉴展示返回舱的立体金属层次，且不改变其他图例的画风。"""
    key = "VIDEO_ART_STYLE"
    previous = os.environ.get(key)
    os.environ[key] = DIMENSIONAL
    try:
        return reentry_capsule.capsule(0, 0, s=2.10, tilt=0.20)
    finally:
        if previous is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = previous


# 每个工厂返回一个可独立缩放的对象。复合组件在此演示如何解包和叠放。
SAMPLES = {
    "capsule": capsule_sample,
    "tail_bundle": lambda: comet_art.tail_bundle(-1.0,0.0,0.18,0.9,dust=True),
    "spiral_galaxy": lambda: galaxy_art.spiral_galaxy(0,0,1.92,inclination=.60,rotation=-.26),
    "planet_surface": lambda: m.Group(*(planet_art.planet_surface(x,0,.80,kind=kind) for x,kind in zip((-1.8,0,1.8),("mars","jupiter","uranus")))),
    "twilight": lambda: space_view.twilight(0,0,5,2.6),
    "crater_profile": lambda: space_view.crater_profile(0,0,1.4),
    "star_point": lambda: space_view.star_point(0,0,.42),
    "visible_band": lambda: spectrum.visible_band(0,0,5,.88,[434,486,656]),
    "photosphere": lambda: solar_art.photosphere(0,0,1.64,spot=True),
    "lunar_globe": lambda: lunar_art.lunar_globe(0,0,1.65,.34,.29),
    "flat_capsule": cabin_flat.capsule,
    "flat_amber_ball": cabin_flat.amber_ball,
    "flat_palm": cabin_flat.palm_up,
    "lab_shell": cabin_art.lab_shell,
    "gold_ball": cabin_art.gold_ball,
    "open_glove": cabin_art.open_glove,
    "relief_earth": lambda: m.Group(orbital_art.relief_earth(620), orbital_art.cloud_bands()),
    "winged_lab": lambda: orbital_art.winged_lab().rotate(.245),
    "eva_suit": lambda: orbital_art.eva_suit().rotate(.31),
    "circle_arc": lambda: m.VGroup(
        space.earth(0, 0, 1.1), space.circle_arc(0, 0, 1.8, math.pi / 2), space.satellite(1.8, 0)
    ),
    "blank_stars": lambda: star_sample(space.blank_stars()),
    "rim_stars": lambda: star_sample(space.rim_stars()),
    "path_piece": path_marker,
    "eye": lambda: optics.eye(0, 0),
    "shapes": shapes,
    "watermark": ui._watermark_label,  # 图鉴保留字样，不受视频水印暂停显示的影响。
    "earth": lambda: space.earth(0, 0, 1.8),
    "shaded_earth": lambda: space.shaded_earth(0, 0, 1.8),
    "stars": lambda: space.stars(cover=True, size=5),
    "satellite": lambda: space.satellite(0, 0, 5),
    "detailed_satellite": space.detailed_satellite,
    "launch": trajectories,
    "small_station": lambda: space.small_station(0, 0).rotate(0.24),
    "station": lambda: space.station(0, 0, 1, 0.24),
    "inside": lambda: m.VGroup(*cabin.inside()[:4]),
    "astronaut": lambda: m.VGroup(*cabin.astronaut()[:2]),
    "window": lambda: cabin.window(0, 0),
    "ball": lambda: cabin.ball(0, 0),
    "hole": lambda: bh.hole(0, 0),
    "disk": lambda: bh.disk(0.42, asym=True),
    "clock": clock,
    "rainbow": lambda: optics.rainbow(0, 0, 1.42, gap=0.07, width=7),
    "sky": lambda: m.VGroup(
        optics.sky(0, 0, 6, 3.6),
        optics.rainbow(0.55, -0.68, 2.1, -0.68, 0.06, 6),
        optics.ground(0, -0.68, 5.92, 1.02),
        optics.sun(-2.1, 1.1),
    ),
    "ray": droplet,
    "ship": lambda: m.VGroup(boat.water(0, -0.32, 6.5, 1), boat.ship(0, 0)),
    "cargo": lambda: m.VGroup(boat.block(-0.8, 0), boat.cargo(0.7, 0, 1.65)),
    "shell": lambda: m.VGroup(
        boat.water(0, -0.57, 4.1, 0.95), boat.shell(0, 0), boat.displacement(0, 0, -0.57)
    ),
    "tank": lambda: m.VGroup(physics.tank(4, 2.5), boat.block(0, -1.2)),
    "force_meter": lambda: physics.force_meter(6),
    "force_arrow": balance,
    "bezier": bezier_sample,
    "parametric": lambda: curves.parametric(lambda t: (6 * t, 1.45 * math.sin(math.tau * t)), w=9),
    "dashed_path": lambda: curves.dashed_path(
        lambda t: (3 * math.cos(math.tau * t), 1.7 * math.sin(math.tau * t)), n=32, w=8
    ),
    "strip": paper,
    "reading": lambda: ui.reading(12.5, "cm"),
    "drawing": diagram,
    "classroom": lambda: m.VGroup(ui.title("比较两次读数"), ui.formula("F = G - T")).arrange(
        m.DOWN, buff=0.48
    ),
    "question": lambda: m.VGroup(
        ui.text("哪一块更大？", size=56), ui.text("想一想", color=GOLD)
    ).arrange(m.UP, buff=0.45),
    "cover": lambda: m.VGroup(frames(), heading("轨道", 4, 1.6, {"轨道": MINT})).arrange(
        m.RIGHT, buff=0.6
    ),
}


class ComponentSample(m.Scene):
    def construct(self):
        name = os.environ["SAMPLE_NAME"]
        item = SAMPLES[name]()
        item.center().scale(min(11.9 / item.width, 6.35 / item.height))
        self.add(item)

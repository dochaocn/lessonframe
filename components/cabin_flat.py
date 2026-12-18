"""正视舱体的矢量色块版，使用与渐变版一致的舱底、舷窗和手腕基准。"""

import math
import manimgx as m
from components.cabin_art import FLOOR_Y
from components.orbital_art import _box, _curve, _egg, _pen, _P

_INK = "#0a1142"
_PAPER = "#fff9eb"
_BLUE = "#4361d6"
_WALL = "#192e79"
_PANEL = "#263f97"
_TRIM = "#7793ff"
_MINT = "#69f4d0"
_ORANGE = "#ff6b29"


def _console():
    g = m.VGroup(_box(0, 0, 192, 307, 25, _INK), _box(0, -5, 180, 289, 20, _PANEL))
    for y in (-98, 0, 98):
        g.add(_box(0, y - 5, 156, 79, 13, _INK))
    for j, h in enumerate([16, 25, 39, 30, 22, 34, 20]):
        g.add(_box(-56 + j * 13, -83 - h / 2, 8, h, 3, _MINT if j < 4 else _BLUE))
    g.add(_egg(50, -111, 9, 9, _ORANGE), _box(50, -88, 20, 6, 3, _TRIM))
    for i in range(4):
        g.add(_box(-13, 12 * i - 23, 95, 6, 3, _BLUE))
    for i in range(3):
        g.add(_egg(52, 16 * i - 21, 4, 4, _MINT if i == 0 else _TRIM))
    for x in (-37, 22):
        g.add(
            _egg(x, 93, 23, 23, _TRIM),
            _egg(x, 93, 16, 16, _WALL),
            _pen([(x, 93), (x + 9 if x > 0 else x - 9, 83)], _PAPER, 4),
        )
    return g


def capsule():
    """舱底位于 y=194，左窗中心 (-449,-14)。可叠加地球或星空。"""
    g = m.VGroup(
        _box(0, 0, 1328, 490, 91, _BLUE),
        _box(0, -9, 1328, 472, 91, _TRIM),
        _box(0, -3, 1298, 448, 77, _INK),
        _box(0, -2, 1272, 420, 65, _WALL),
        _box(0, -13, 1238, 371, 55, _PANEL),
        _box(0, -9, 672, 404, 30, _WALL),
    )
    for side in (-1, 1):
        x = side * 646
        g.add(
            _box(x, 0, 23, 173, 10, _INK),
            _box(x, 0, 11, 137, 5, _MINT),
            _box(side * 333, -7, 7, 372, 3, _INK),
        )
        for y in (-169, 152):
            for u in (374, 570):
                g.add(_egg(u * side, y, 4, 4, _TRIM))
        for j in range(5):
            g.add(_box((415 + j * 24) * side, -229, 14, 6, 3, _INK))
        for j in range(8):
            g.add(_box((48 + j * 65) * side, 228, 31, 6, 3, _INK))
    g.add(_box(0, -222, 638, 26, 13, _INK), _box(0, -222, 602, 10, 5, _PAPER))
    # Alternating light and dark porthole bands, no gradient or glow.
    port = m.VGroup(
        _egg(0, 6, 120, 120, _INK),
        _egg(0, 0, 120, 120, _BLUE),
        _egg(0, 0, 112, 112, _TRIM),
        _egg(0, 0, 93, 93, _INK),
    )
    for i in range(8):
        angle = math.pi * i / 4
        port.add(_egg(102 * math.cos(angle), 102 * math.sin(angle), 5, 5, _WALL))
    for x, y in ((-58, -49), (28, -73), (71, 20), (-58, 49)):
        port.add(_egg(x, y, 2, 2, _PAPER))
    g.add(port.shift(_P(-449, -14)), _console().shift(_P(464, 0)))
    g.add(_box(0, FLOOR_Y + 8, 1170, 21, 9, _INK), _box(0, FLOOR_Y, 1170, 6, 3, _MINT))
    for j in range(-12, 13):
        g.add(_box(j * 45, FLOOR_Y + 11, 5, 8 if j % 4 == 0 else 4, 1, _BLUE))
    return g


def amber_ball(radius=34):
    """金橙双色球。上左侧硬边高光，几何下缘为测距基准。"""
    g = m.VGroup(
        _egg(0, 0, 34, 34, _ORANGE), _egg(-4, -4, 28, 28, "#ffca32"), _egg(-12, -14, 8.5, 8.5, _PAPER)
    )
    return g.scale(radius / 34, about_point=m.ORIGIN)


def palm_up():
    """平伸的手掌，腕关节位于原点，托球接触点为 (43,-17)。"""
    return m.VGroup(
        _box(36, 4, 81, 39, 18, "#bcc7ed"),
        _box(41, -1, 78, 32, 16, _PAPER),
        _curve(
            _PAPER,
            [(3, 1), (2, -12, 8, -21, 19, -19), (33, -18, 41, -8, 36, -2), (28, 2, 21, -3, 16, 6)],
        ),
        _box(0, 3, 18, 51, 5, _INK),
        _box(1, 3, 9, 50, 3, _ORANGE),
    )

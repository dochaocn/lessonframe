"""舱内侧视插画。原点为舱体中心、球心或腕关节，设计坐标向右向下。"""

import math

import manimgx as m
import numpy as np

from components.motion import smooth
from components.orbital_art import _P, U, _arc, _box, _curve, _egg, _pen

G = m.VGroup
FLOOR_Y = 194
_NAVY = "#0c1738"
_RIM = ["#e7f5ff", "#97b7ed", "#526cad", "#364682", "#839cdc"]
_EDGE = ["#627dbe", "#293c75", "#172654", "#435d95"]
_MINT = "#70f8ed"


def _rail(x, y, length, angle=0):
    g = G(
        _box(0, 0, length, 16, 8, "#101e4a", "#6783b3", 1.4),
        _box(0, 0, length - 12, 9, 4, "#4f94df"),
        _box(0, 0, length - 22, 5, 2, "#c3faff"),
    )
    return g.rotate(angle).shift(_P(x, y))


def _window():
    g = G(
        _egg(0, 5, 121, 121, "#0a1136", alpha=0.76),
        _egg(0, 0, 118, 118, _RIM, "#9bbff4", 1.3),
        _egg(0, 0, 109, 109, _EDGE),
        _egg(0, 0, 92, 92, "#0a1433", "#7c9bd3", 3),
        _egg(0, 0, 85, 85, ["#040e2c", "#081842", "#132459"], "#0b1134", 3),
    )
    for i in range(12):
        t = i * math.pi / 6
        x, y = 100 * math.cos(t), 100 * math.sin(t)
        g.add(
            _egg(x, y, 5, 5, "#192853"),
            _egg(x, y - 1, 3.3, 3.3, "#b8ddff"),
            _pen([(x - 1.7, y), (x + 1.7, y - 2)], "#6585ab", 1),
        )
    for x, y, r in [
        (-56, -48, 1.6),
        (51, -48, 1),
        (67, 6, 1.3),
        (-66, 10, 1),
        (-18, -73, 1.1),
        (-40, 61, 1.5),
        (48, 49, 1.2),
    ]:
        g.add(_egg(x, y, r, r, "#deffff"))
    g.add(
        _arc(0, 0, 85, 3.35, 4.78, "#9ceeff", 2.8, 0.82),
        _arc(0, 0, 86, 0.08, 1.22, "#6ba5ff", 2.6, 0.82),
    )
    return g


def _instrument(i):
    g = G(
        _box(0, 3, 186, 101, 16, "#0b1435"),
        _box(0, 0, 184, 99, 15, _EDGE, "#5b79ae", 1.7),
        _box(0, 0, 170, 86, 11, _NAVY, "#091332", 1.8),
    )
    for s in (-1, 1):
        g.add(_egg(74 * s, -32, 2, 2, "#99b8da"), _egg(74 * s, 32, 2, 2, "#7995be"))
    if i == 0:
        g.add(_box(-18, 0, 104, 57, 6, "#0f284e", "#425c93", 1))
        for j in range(8):
            h = (12, 19, 26, 16, 21, 29, 21, 15)[j]
            g.add(_box(-56 + 11 * j, 15 - h / 2, 6, h, 2, ["#95ecfe", "#3e97d4"]))
        g.add(
            _egg(56, -10, 9, 9, "#264275", "#577ab4", 1.6),
            _egg(56, -10, 4, 4, _MINT),
            _box(56, 15, 18, 5, 2, "#fcbd64"),
        )
    elif i == 1:
        for j in range(6):
            g.add(
                _box(-16, j * 9 - 22.5, 105, 5, 2.4, "#364e7a"),
                _box(-16, j * 9 - 23.5, 105, 3, 1.5, "#0a102d"),
            )
        for j in range(3):
            g.add(
                _box(55, j * 17 - 17, 18, 8, 3, "#3e5887"),
                _box(55, j * 17 - 18, 13, 4, 1, _MINT if j == 1 else "#768ab4"),
            )
    else:
        for x in (-38, 12):
            g.add(
                _egg(x, 0, 22, 22, "#091533", "#425780", 2),
                _arc(
                    x,
                    0,
                    19,
                    -3.8,
                    0.2 if x < 0 else -1,
                    "#8accff" if x < 0 else "#bc9bff",
                    3.5,
                ),
                _egg(x, 0, 11, 11, _EDGE),
                _egg(x, 0, 6, 6, "#91a8d9"),
            )
        for j in range(4):
            g.add(_box(56, 10 * j - 15, 14, 4, 1, _MINT if j > 1 else "#35517b"))
    return g


def lab_shell():
    """返回固定侧视舱壁、舷窗与设备。舷窗中心在 (-449,-14)，地板亮线在 y=194。"""
    g = G(
        _box(0, 9, 1330, 491, 93, "#060d2b", alpha=0.8),
        _box(0, 0, 1328, 490, 91, _RIM, "#a0bcff", 1.7, dir=(0, 1)),
        _box(0, 0, 1307, 470, 82, _EDGE, "#485d98", 2),
        _box(0, 0, 1270, 432, 67, "#081638", "#9fbbeb", 2),
        _box(
            0,
            -3,
            1240,
            400,
            52,
            ["#253d74", "#1b3063", "#101e46", "#101a3b", "#1e3460"],
            dir=(0, 1),
        ),
    )
    # Back wall seams stay outside of the ball's measuring area.
    for side in (-1, 1):
        g.add(
            _box(
                side * 480,
                -6,
                264,
                381,
                31,
                ["#293f75", "#1b3059", "#152445"],
                "#0d193d",
                3,
            ),
            _box(side * 480, -6, 251, 369, 26, None, "#435f93", 1.4),
            _box(side * 335, -3, 12, 385, 6, "#0b1737"),
            _box(side * 335, -3, 5, 375, 2, "#354e81"),
        )
        for h in (-145, 128):
            g.add(_rail(side * 646, h, 80, math.pi / 2))
        for x in (376, 572):
            for y in (-171, 156):
                g.add(
                    _egg(side * x, y, 4, 4, "#152447"),
                    _egg(side * x, y - 1, 2.65, 2.65, "#7494c8"),
                )
        for i in range(6):
            g.add(
                _box(
                    side * (403 + 25 * i),
                    -226,
                    14,
                    7,
                    3,
                    "#a2c8ff" if i < 4 else "#687ab0",
                )
            )
        for i in range(10):
            g.add(_box(side * (32 + 55 * i), 226, 23, 6, 2, "#182953"))
        g.add(
            _box(side * 608, -5, 12, 104, 5, "#10193c"),
            _box(side * 608, -6, 5, 82, 2, "#798dbb"),
        )
        for h in (-85, 85):
            g.add(
                _box(side * 650, h, 28, 24, 5, _EDGE),
                _egg(side * 650, h, 5, 5, "#9cbaf3"),
            )
    g.add(
        _rail(0, -225, 658),
        _box(0, -193, 639, 12, 6, "#5479bd", alpha=0.43),
        _box(0, -196, 616, 4, 2, "#9cc5fc", alpha=0.7),
    )
    for i in range(3):
        g.add(_instrument(i).shift(_P(464, -121 + i * 115)))
    g.add(_window().shift(_P(-449, -14)))
    for dy in (-154, 128):
        for j in range(4):
            g.add(_box(-449 + (j - 1.5) * 24, dy, 14, 4, 2, "#647dab"))
    g.add(_box(0, 204, 1176, 20, 8, "#132b4b"), _box(0, 202, 1172, 12, 4, "#237088"))
    for width, opacity in [(20, 0.09), (12, 0.15), (7, 0.48), (4, 1)]:
        g.add(_pen([(-582, FLOOR_Y), (582, FLOOR_Y)], _MINT, width, opacity))
    for j in range(-24, 25):
        g.add(_box(23 * j, 205, 2.6, 7 if j % 4 == 0 else 4, 1, "#72aec0"))
    return g


def gold_ball(radius=34):
    """半径按设计坐标指定。所有高光都在球内，测距以几何下缘为准。"""
    g = G(_egg(0, 0, 34, 34, ["#fff4ad", "#ffcc49", "#ff9223", "#cc4c16", "#ffce58"]))
    for j in range(23):
        q = j / 22
        rgb = tuple(
            round(a + (b - a) * q) for a, b in zip((255, 156, 23), (255, 236, 114))
        )
        r = 28 - 18 * q
        g.add(_egg(-3 - 7 * q, -3 - 8 * q, r, r, f"#{bytes(rgb).hex()}"))
    g.add(
        _arc(0, 0, 32.7, 0.06, 1.87, "#ffd672", 1.8),
        _egg(-11, -13, 8.5, 7, "#fffde6"),
        _egg(0, -21, 2.6, 2.6, "#fff5d9"),
    )
    return g.scale(radius / 34, about_point=m.ORIGIN)


def open_glove():
    """朝右的托球手套，腕关节为原点。平放时上缘接触点 (43,-17)。"""
    shell = ["#ffffff", "#e5efff", "#89a7d4", "#485988"]
    g = G(
        _box(36, 4, 81, 39, 18, shell, "#213966", 1.5, dir=(0, 1)),
        _box(45, -9, 70, 16, 8, ["#faffff", "#cbdcff"], dir=(0, 1)),
        _curve(None, [(25, 4), (47, 10, 69, 8, 77, 3)], "#5574a6", 2),
        _curve(
            shell,
            [
                (3, 1),
                (1, -12, 9, -21, 20, -19),
                (41, -18, 46, -7, 36, -2),
                (28, 2, 21, -3, 16, 6),
            ],
            "#5874a6",
            1.2,
        ),
        _box(0, 3, 18, 51, 5, ["#577aaa", "#0e2245"]),
        _box(1, 3, 9, 50, 3, ["#ffd26c", "#ff691e", "#be3e1a"]),
    )
    return g


def _turn(angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[c, -s], [s, c]])


def _segment(item):
    # Use undeformed control points for every frame, even after many rotations.
    parts = [
        (v, v.points[:, :2] * np.array([1, -1]) / U)
        for v in item.family_members_with_points()
    ]

    def place(center, linear, anchor=(0, 0)):
        offset = center - linear @ anchor - [800, 450]
        for v, basis in parts:
            xy = basis @ linear.T + offset
            v.set_points(
                np.column_stack((xy[:, 0] * U, -xy[:, 1] * U, np.zeros(len(xy))))
            )

    return place


def release_rig(suit, palm, contact, *, scale=0.47):
    """返回人物及 pose(秒数, 松手进度)。接触点使用与舱体一致的设计坐标。"""
    pack, arm, outer, inner, chest, other, head, _ = suit
    group = m.VGroup(pack, outer, inner, arm[0], arm[1], palm, chest, other, head)
    body = _segment(m.VGroup(pack, chest))
    helmet = _segment(head)
    upper, lower, hand = _segment(arm[0]), _segment(arm[1]), _segment(palm)
    rest = _segment(other)
    legs = [
        (_segment(m.VGroup(k[0], k[2])), _segment(k[1]), _segment(k[3]))
        for k in (outer, inner)
    ]
    humerus = math.hypot(90, 76)
    forearm = math.hypot(23, 82)
    # At release the inside edge of the glove is tangent to the bottom of the sphere.
    a0, b0 = 0.215, 0.135
    shoulder0 = np.asarray(contact) - scale * (
        np.array([43, -17]) + _turn(a0) @ [humerus, 0] + _turn(b0) @ [forearm, 0]
    )
    flip = np.diag([-scale, scale])
    pivot = np.array([-60, -42])
    center = shoulder0 - flip @ pivot

    def pose(t, phase):
        drift = smooth((t - 0.65) / 2.7)
        sway = math.sin(0.6 * t)
        theta = drift * (0.045 * sway - 0.04)
        torso = _turn(theta) @ flip
        origin = center + drift * np.array(
            [-46 + 6 * math.sin(0.53 * t), -6 + 6 * sway]
        )
        body(origin, torso)
        # Shoulder, elbow and wrist retract in sequence, without pushing the ball.
        a = a0 + 0.72 * smooth(phase * 1.13) + drift * 0.047 * sway
        b = (
            b0
            + 0.53 * smooth((phase - 0.09) / 0.91)
            + drift * 0.075 * math.sin(0.7 * t + 0.5)
        )
        w = 0.78 * smooth((phase - 0.12) / 0.88) + drift * 0.06 * math.sin(0.72 * t)
        shoulder = origin + torso @ pivot
        elbow = shoulder + _turn(a) @ [scale * humerus, 0]
        wrist = elbow + _turn(b) @ [scale * forearm, 0]
        upper(shoulder, _turn(a - math.atan2(-76, 90)) @ flip, pivot)
        lower(elbow, _turn(b - math.atan2(-82, 23)) @ flip, [-150, -118])
        hand(wrist, scale * _turn(w))
        neck = np.array([-5, -97])
        helmet(
            origin + torso @ neck,
            _turn(0.18 - 0.02 * smooth(phase) + 0.035 * math.sin(t * 0.83)) @ torso,
            neck,
        )
        rest(
            origin + torso @ [67, -41],
            _turn(0.12 + 0.09 * math.sin(0.62 * t)) @ torso,
            [67, -41],
        )
        for j, (thigh, shin, foot) in enumerate(legs):
            hip, knee, ankle = [
                ((-42, 73), (-170, 150), (-150, 298)),
                ((22, 77), (13, 208), (56, 361)),
            ][j]
            beat = t * 0.71 + j * math.pi
            thigh_matrix = (
                _turn((0.08 if not j else -0.39) + 0.085 * math.sin(beat)) @ torso
            )
            shin_matrix = (
                _turn((-0.47 if not j else -0.23) + 0.12 * math.sin(beat - 0.68))
                @ torso
            )
            knee_pos = origin + torso @ hip + thigh_matrix @ (np.subtract(knee, hip))
            ankle_pos = knee_pos + shin_matrix @ (np.subtract(ankle, knee))
            thigh(origin + torso @ hip, thigh_matrix, hip)
            shin(knee_pos, shin_matrix, knee)
            foot(ankle_pos, _turn(0.12 * math.sin(beat - 0.83)) @ shin_matrix, ankle)

    return group, pose

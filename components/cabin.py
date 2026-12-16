"""太空舱与可动人物。使用独立的肩关节点驱动右臂。"""

import math

import manimgx as m

from components.astronomy import earth
from components.classroom import THEME as T
from components.drawing import disc as dot
from components.drawing import line, p, ring
from components.drawing import plate as _plate

W, A, G, V = T.ink, T.primary, T.accent, "#B6A4FF"
NAVY, STEEL, PALE = "#101F38", "#466184", "#C1D4ED"
group = m.VGroup
FLOOR = -1.61


def plate(x, y, w, h, c, r=0.04, angle=0):
    return _plate(x, y, w, h, c, r, angle)


def ball(x, y, r=0.285):
    return group(
        dot(x, y, "#BE571D", r),
        dot(x - 0.024 * r, y + 0.065 * r, "#F99328", r * 0.91),
        dot(x - 0.12 * r, y + 0.19 * r, G, 0.76 * r),
        dot(x - 0.32 * r, y + 0.42 * r, "#FFFBDA", 0.275 * r),
        ring(x, y, r, "#FFE294", 2),
    )


def astronaut(standing=False):
    """返回身体、可绕肩转动的右臂和关节。靴子与地板是否接触可独立检查。"""
    ice, slate = "#EAF6FF", "#728DAF"
    body = group(
        plate(-0.38, 0.08, 0.56, 1.04, slate, 0.13),
        plate(-0.46, 0.15, 0.32, 0.79, PALE, 0.09),
        plate(-0.54, 0.19, 0.1, 0.63, V),
        plate(-0.53, -0.06, 0.26, 0.87, PALE, 0.12, -0.32),
        dot(-0.66, -0.48, ice, 0.146),
    )
    for d in [-1, 1]:
        tilt = 0 if standing else -d * 0.38
        x = d * (0.21 if standing else 0.355)
        body.add(
            plate(d * 0.21, -0.54, 0.355, 0.58, PALE, 0.12, -tilt),
            plate(x, -0.83, 0.35, 0.53, ice, 0.11, tilt),
            plate(x, -0.83, 0.35, 0.10, slate, 0.02, tilt),
            plate(x + 0.048, -1.06, 0.46, 0.235, PALE, 0.09, tilt),
            plate(x + 0.048, -1.142, 0.47, 0.09, slate, 0.03, tilt),
        )
    body.add(
        plate(0, 0.02, 0.91, 1.03, PALE, 0.21),
        plate(0.045, 0.075, 0.84, 0.86, ice, 0.19),
        plate(0, -0.323, 0.9, 0.134, slate),
        plate(0.058, -0.32, 0.236, 0.156, NAVY),
        plate(0.05, -0.314, 0.146, 0.08, G),
        plate(0.075, 0.063, 0.5, 0.345, slate, 0.064),
        plate(0.074, 0.077, 0.434, 0.234, NAVY),
        plate(0.07, 0.13, 0.326, 0.04, A),
        dot(-0.036, 0.02, G, 0.031),
        dot(0.07, 0.02, V, 0.031),
        plate(0, 0.46, 0.81, 0.203, slate, 0.08),
        plate(0.015, 0.51, 0.83, 0.125, V),
        dot(0, 1.015, PALE, 0.61),
        dot(0.015, 1.07, ice, 0.564),
        plate(-0.535, 1.0, 0.21, 0.414, slate, 0.092),
        plate(-0.55, 1.04, 0.135, 0.296, V, 0.062),
        plate(0.11, 1.01, 0.999, 0.81, "#7696C4", 0.393),
        plate(0.121, 1.027, 0.944, 0.728, "#0A1831", 0.358),
        plate(0.128, 1.055, 0.861, 0.592, "#142E59", 0.29),
        plate(0.123, 0.976, 0.84, 0.462, "#102345", 0.222),
        plate(-0.08, 1.22, 0.247, 0.069, "#95CBFF", 0.034, 0.36),
        dot(0.104, 1.266, W, 0.036),
        plate(0.22, 0.808, 0.339, 0.034, A, 0.017, 0.09),
    )
    arm = group(
        dot(0.36, 0.28, slate, 0.2),
        plate(0.66, 0.28, 0.68, 0.336, PALE, 0.14),
        plate(0.71, 0.317, 0.59, 0.231, ice, 0.11),
        plate(0.635, 0.28, 0.102, 0.332, V),
        plate(0.968, 0.28, 0.128, 0.302, slate),
        plate(1.22, 0.28, 0.42, 0.29, ice, 0.107),
        plate(1.4, 0.28, 0.104, 0.294, slate),
        plate(1.601, 0.28, 0.355, 0.23, PALE, 0.111),
        plate(1.613, 0.315, 0.34, 0.16, ice, 0.072),
        plate(1.507, 0.38, 0.149, 0.079, ice, 0.039, 0.3),
    )
    if standing:
        arm.rotate(-1.34, about_point=p(0.36, 0.28))
    return body, arm, p(0.36, 0.28)


def cabin():
    hull = group(
        plate(0, 0.14, 10.8, 3.98, "#486083", 0.64),
        plate(0, 0.14, 10.68, 3.86, "#233D60", 0.59),
        plate(0, 0.14, 10.36, 3.53, NAVY, 0.48),
        plate(0, 1.965, 5.4, 0.065, "#99C5E9"),
        plate(0, FLOOR - 0.05, 9.44, 0.11, "#326A80"),
        line((-4.72, FLOOR), (4.72, FLOOR), A, 4),
    )
    for d in (-1, 1):
        for y in [-0.89, 0.14, 1.17]:
            hull.add(plate(d * 5.313, y, 0.086, 0.663, "#94ABCB"))
        for i in range(5):
            hull.add(plate(d * (3.18 + i * 0.23), 1.95, 0.123, 0.061, V, 0.02))
        for i in range(10):
            hull.add(plate(d * (0.25 + i * 0.46), FLOOR - 0.13, 0.135, 0.046, STEEL, 0.02))
    return hull


def window(x, y):
    g = group(
        dot(x, y, "#344F77", 0.875),
        ring(x, y, 0.793, "#6884A6", 3),
        dot(x, y, T.background, 0.69),
        earth(x - 0.04, y - 0.07, 0.466),
    )
    for i in range(8):
        a = i * math.pi / 4
        g.add(dot(x + 0.79 * math.sin(a), y + 0.79 * math.cos(a), PALE, 0.028))
    return g


def inside(released=False):
    body, arm, pivot = astronaut()
    if released:
        arm.rotate(-0.95, about_point=pivot)
    shift = p(-1.65, 0)
    room = group(cabin(), window(-3.89, 0.22))
    for y in (-0.8, 0.18, 1.16):
        room.add(
            plate(4.22, y, 1.15, 0.77, "#243956", 0.11),
            plate(4.22, y, 1.07, 0.69, "#142945", 0.08),
            plate(4.22, y + 0.105, 0.61, 0.079, STEEL),
            plate(4.05, y - 0.099, 0.275, 0.05, V),
            dot(4.48, y - 0.099, A, 0.04),
        )
    return room, body.shift(shift), arm.shift(shift), ball(0, 0.69), pivot + shift

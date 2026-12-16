"""二维基础图元。点为 (x, y)，线宽按 ManimGX 的 stroke_width 传入。"""

import manimgx as m
import numpy as np

from components.classroom import THEME


def p(x, y):
    return np.array([x, y, 0.0], float)


def line(a, b, c=THEME.line, w=2):
    return m.Line(p(*a), p(*b), color=c, stroke_width=w)


def ring(x, y, r, c, w=2, opacity=1):
    return m.Circle(radius=r, color=c, stroke_width=w, stroke_opacity=opacity).shift(p(x, y))


def disc(x, y, c, r):
    return m.Circle(radius=r, fill_color=c, fill_opacity=1, stroke_width=0).shift(p(x, y))


def plate(x, y, w, h, c, r=0, angle=0):
    kw = {"width": w, "height": h, "fill_color": c, "stroke_width": 0, "fill_opacity": 1}
    ob = m.RoundedRectangle(corner_radius=min(r, w / 2, h / 2), **kw) if r else m.Rectangle(**kw)
    return ob.rotate(angle).move_to(p(x, y))


def bracket(x, lo, hi, c=THEME.accent):
    return m.VGroup(
        line((x, lo), (x, hi), c, 3), *[line((x - 0.115, y), (x + 0.115, y), c, 3) for y in (lo, hi)]
    )


def arrow(a, b, c, w=5):
    return m.Arrow(p(*a), p(*b), color=c, stroke_width=w, buff=0)


def dot(x, y, c=THEME.primary, r=0.053):
    return m.Dot(p(x, y), color=c, radius=r)


def panel(x, y, w, h, fill=THEME.surface, c=THEME.line, opacity=0.37, *, radius=0.17, stroke=1.4):
    return m.RoundedRectangle(
        width=w,
        height=h,
        corner_radius=radius,
        fill_color=fill,
        fill_opacity=opacity,
        stroke_width=stroke,
        color=c,
    ).move_to(p(x, y))


def dash(a, b, c=THEME.muted, w=2.5, *, length=0.11):
    return m.DashedLine(p(*a), p(*b), dash_length=length, stroke_width=w, color=c)


def polyline(points, c, w=3.5):
    ob = m.VMobject(color=c, stroke_width=w)
    ob.set_points_as_corners([p(*xy) for xy in points])
    return ob


def poly(points, c, fill=None, w=2, opacity=1):
    return m.Polygon(
        *[p(*u) for u in points], color=c, stroke_width=w, fill_color=fill or c, fill_opacity=opacity
    )


def rect(x, y, w, h, c=THEME.line, fill=None, op=1, stroke=1.8):
    return m.Rectangle(
        width=w, height=h, color=c, fill_color=fill or c, fill_opacity=op, stroke_width=stroke
    ).move_to(p(x, y))


def bar(x, y, w, h, c):
    return m.Rectangle(width=w, height=h, stroke_width=0, fill_color=c, fill_opacity=1).move_to(
        [x, y, 0]
    )

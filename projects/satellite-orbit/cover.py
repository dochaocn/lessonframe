"""轨道实验室 · 静态封面。卫星位于以地心为圆心的青色轨道上。"""
import math
import random

import manimgx as m

from components.astronomy import detailed_satellite as satellite
from components.cover import CourseCover, THEME
from scenes.visuals import earth, ring, dot, p


def sky():
    stars = m.VGroup()
    rng = random.Random(42)
    for _ in range(240):
        x, y = rng.uniform(-7, 7), rng.uniform(-3.95, 3.95)
        if x > .72 or abs(y) > 3.1:
            stars.add(dot(x, y, rng.choice(["#648AAD", "#385676", "#CDE7FF"]), rng.uniform(.006, .021)))
    for x, y in [(1.32, 2.48), (5.8, 1.18), (1.03, -.6), (-1.48, 3.19), (6.12, 3.16)]:
        stars.add(m.Polygon(*[p(x+dx, y+dy) for dx, dy in [
            (0,.125),(.025,.025),(.09,0),(.025,-.025),(0,-.125),(-.025,-.025),(-.09,0),(-.025,.025)]],
            fill_color="#FFF2BC", fill_opacity=1, stroke_width=0))
    return stars


class OrbitCover(CourseCover):
    def draw_cover(self, project, w, h):
        unit = min(w, h)
        angle = math.radians(24)
        r = unit * .83
        # 以卫星位置反推地心，保持机翼沿轨道切线。
        sx, sy = (w * .11, -h * .105) if w > h else (0, -h * .025)
        x, y = sx + r * math.sin(angle), sy - r * math.cos(angle)
        radius = unit * .555
        self.add(sky().shift(m.DOWN * h * .34))
        for i in range(18):
            self.add(ring(x, y, radius + .035*i, "#499DFF", 19, .12*(1-i/18)**2))
        self.add(earth(x, y, radius))
        self.add(ring(x, y, r, THEME.primary, 4),
                 ring(x, y, r+.13, THEME.primary, 1.5, .27))
        craft = satellite()
        craft.scale(unit * .66 / craft.width, about_point=m.ORIGIN)
        self.add(craft.rotate(angle, about_point=m.ORIGIN).shift(p(sx, sy)))
        self.add_title(project["title"], w, h, split_after="，")

"""轨道实验室 · 静态封面。卫星位于以地心为圆心的青色轨道上。"""
import math
import random

import manimgx as m

from components.astronomy import detailed_satellite as satellite
from components.cover import CourseCover, THEME, heading
from scenes.visuals import earth, ring, dot, line, p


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
        if not 1.7 < w/h < 1.85:
            return super().draw_cover(project, w, h)
        x, y, r = 6.5, -3.55, 5.75
        angle = math.radians(32)
        self.add(sky())
        for i in range(18):
            self.add(ring(x, y, 3.8 + .045*i, "#499DFF", 19, .12*(1-i/18)**2))
        self.add(earth(x, y, 3.8))
        self.add(ring(x, y, r, THEME.primary, 4),
                 ring(x, y, r+.13, THEME.primary, 1.5, .27))
        for a in [.10, 1.21]:
            self.add(dot(x-r*math.sin(a), y+r*math.cos(a), THEME.primary, .075))
        self.add(satellite().rotate(angle, about_point=m.ORIGIN)
                 .shift(p(x-r*math.sin(angle), y+r*math.cos(angle))))
        title = project["title"].replace("卫星", "卫星\n").replace("，", "，\n")
        words = heading(title, 6.38, 5.7, {"却掉不下来？": THEME.primary})
        self.add(words.shift((-w*.43 - words.get_left()[0])*m.RIGHT))

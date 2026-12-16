"""轨道实验室 · 静态封面。卫星位于以地心为圆心的青色轨道上。"""
import math
import random

import manimgx as m

from components.cover import CourseCover, THEME, heading
from scenes.visuals import earth, ring, dot, line, p


def satellite():
    # 局部横轴沿轨道切线，天线朝地心。
    obj = m.VGroup()

    def plate(x, y, width, height, color):
        obj.add(m.Rectangle(width=width, height=height, stroke_width=0,
                            fill_color=color, fill_opacity=1).move_to(p(x, y)))

    plate(0, 0, 1.68, .13, "#AAC5E5")
    for side in [-1, 1]:
        x = 1.38 * side
        plate(x, 0, 1.46, .86, "#CAE9FF")
        for i in range(6):
            for j in range(3):
                plate(x + (i-2.5)*.232, (j-1)*.263, .21, .24,
                      ["#18438E", "#225FB6", "#3880DF"][(i+j)//3])
        plate(x, -.44, 1.46, .055, "#638EB8")
    plate(0, .04, .94, .89, "#F8B742")
    plate(0, .18, .94, .55, "#FFDB70")
    plate(0, -.34, .94, .16, "#E68732")
    for x in [-.42, .42]:
        plate(x, .02, .075, .92, THEME.ink)
    for x in [-.15, 0, .15]:
        plate(x, .17, .07, .22, "#714326")
    plate(0, .54, .53, .13, "#A2C5DF")
    plate(0, .66, .38, .12, THEME.ink)
    plate(0, -.52, .17, .24, "#B2C7DD")
    for x in [-.52, .52]:
        obj.add(line((x, -.87), (0, -1.24), "#D0E5F9", 2))
    obj.add(m.Arc(radius=.58, start_angle=0, angle=math.pi, arc_center=p(0, -.94),
                  fill_color="#F5F9FF", fill_opacity=1, stroke_width=0).stretch(.58, 1,
                  about_point=p(0, -.94)), dot(0, -1.24, THEME.accent, .09))
    return obj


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

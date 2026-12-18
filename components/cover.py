"""独立静态封面。课程可在工程根目录用 cover.py 自定义构图。"""
import json
import os
import re
from pathlib import Path

import manimgx as m

from components.classroom import THEME
from styles.art import material_fill
from styles.classroom import DARK


def wrap_title(title):
    """优先沿标题已有换行、标点或词间空格断成两行。"""
    if "\n" in title or len(title) < 8:
        return title
    middle = len(title) / 2
    breaks = [i for i in range(1, len(title)) if title[i-1] in "，、：。？！,;: "
              and len(title) / 4 <= i <= 3 * len(title) / 4]
    if not breaks:
        # 没有标点时，优先把问句或谓语留在下一行。
        breaks = [match.start() for match in re.finditer("为什么|怎样|如何|其实是?|是不是|是|不会|会|能否|可以|却", title)
                  if len(title) / 3 <= match.start() <= 2 * len(title) / 3]
    if not breaks:
        breaks = [i for i in range(1, len(title)) if not title[i].isascii()
                  and title[i] not in "，。！？：、）》”" and title[i-1] not in "（《“"]
    if not breaks:
        return title
    pos = min(breaks, key=lambda i: abs(i - middle))
    return title[:pos].rstrip() + "\n" + title[pos:].lstrip()


def heading(title, width, height, highlights=None):
    text = m.Text(title, font=THEME.font, font_size=96, weight=m.BOLD, color=THEME.ink,
                  line_spacing=.25, t2c=highlights or {})
    return text.scale(min(1, width / text.width, height / text.height)).center()


def frames():
    """三张错开的画幅组成通用图标。"""
    group = m.VGroup()
    for angle, fill in [(24, THEME.line), (12, THEME.surface), (0, THEME.primary)]:
        page = m.RoundedRectangle(width=3.8, height=2.75, corner_radius=.28,
                                  color=THEME.background, stroke_width=3)
        material_fill(page, fill, shades=["#EAF6FF", fill, "#284775", fill])
        group.add(page.rotate(angle * m.DEGREES, about_point=page.get_corner(m.DL)))
    group.add(m.Polygon([-.38, .67, 0], [-.38, -.67, 0], [.74, 0, 0],
                        fill_color=THEME.background, fill_opacity=1, stroke_width=0))
    return group.center()


class CourseCover(m.Scene):
    def construct(self):
        project = json.loads(Path(os.environ["VIDEO_PROJECT"]).read_text(encoding="utf-8"))
        self.draw_cover(project, m.config.frame_width, m.config.frame_height)

    def add_title(self, title, w, h, *, split_after=None):
        """横版左上对齐、竖版上方居中。断行只改变位置，保留原片名和标点。"""
        if split_after and split_after in title and not title.endswith(split_after):
            pos = title.index(split_after) + len(split_after)
            lines = [title[:pos], title[pos:]]
        else:
            lines = wrap_title(title).splitlines()
        wide = w > h
        width = w * (.77 if wide else .88)
        colors = ("#FFFAF0", "#FFBC4C") if THEME == DARK else (THEME.ink, THEME.primary)
        y = h * .418
        for i, line in enumerate(lines):
            text = m.Text(line, font=THEME.font, font_size=96, weight=m.BOLD,
                          color=colors[1] if i == len(lines) - 1 else colors[0])
            height = min(w, h) * (.098 if i == 0 and len(lines) > 1 else .132)
            text.scale(min(width / text.width, height / text.height))
            x = -w * .44 + text.width / 2 if wide else 0
            self.add(text.move_to([x, y - text.height / 2, 0]))
            y -= text.height + h * .03

    def draw_cover(self, project, w, h):
        self.add_title(project["title"], w, h)
        graphic = frames()
        graphic.scale(min(w * .68 / graphic.width, h * .48 / graphic.height))
        self.add(graphic.move_to([w * .10 if w > h else 0, -h * .16, 0]))

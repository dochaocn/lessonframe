"""独立静态封面。课程可在工程根目录用 cover.py 自定义构图。"""
import json
import os
import re
from pathlib import Path

import manimgx as m

from components.classroom import THEME
from styles.classroom import layout_for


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
                                  fill_color=fill, fill_opacity=1,
                                  color=THEME.background, stroke_width=3)
        group.add(page.rotate(angle * m.DEGREES, about_point=page.get_corner(m.DL)))
    group.add(m.Polygon([-.38, .67, 0], [-.38, -.67, 0], [.74, 0, 0],
                        fill_color=THEME.background, fill_opacity=1, stroke_width=0))
    return group.center()


class CourseCover(m.Scene):
    def construct(self):
        project = json.loads(Path(os.environ["VIDEO_PROJECT"]).read_text(encoding="utf-8"))
        self.draw_cover(project, m.config.frame_width, m.config.frame_height)

    def draw_cover(self, project, w, h):
        content = w * (1 - 2 * layout_for(w, h).margin)
        wide = w / h >= 1.3
        graphic = frames()
        graphic.scale(min(content * (.36 if wide else .56) / graphic.width,
                          h * (.65 if wide else .35) / graphic.height))
        title = wrap_title(project["title"].strip())
        highlight = {title.splitlines()[-1]: THEME.primary} if "\n" in title else {}
        words = heading(title, content * (.59 if wide else 1),
                        h * (.74 if wide else .39), highlight)
        if wide:
            words.shift((-content / 2 - words.get_left()[0]) * m.RIGHT)
            graphic.shift((content / 2 - graphic.width / 2) * m.RIGHT)
            self.add(words, graphic)
        else:
            self.add(m.VGroup(graphic, words).arrange(m.DOWN, buff=h * .085))

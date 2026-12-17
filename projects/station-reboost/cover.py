"""空间站抬轨封面。两版均以地心为参照，展示不同高度的轨道。"""
import manimgx as m

from components.cover import CourseCover
from scenes.art import A, earth, ring, stars, station


class ReboostCover(CourseCover):
    def draw_cover(self, project, w, h):
        self.add(stars(True).shift(m.DOWN * h * .33))
        unit = min(w, h)
        sx, sy = (w * .125, -h * .15) if w > h else (0, -h * .065)
        # 两条轨道共用地心，空间站居于外圈。
        x, y = sx + .30 * unit, sy - .72 * unit
        for r, color, width in [(.78, A, 4), (.665, "#496EAB", 4), (.58, "#284878", 12)]:
            self.add(ring(x, y, r * unit, color, width))
        self.add(earth(x, y, unit * .56))
        self.add(station(sx, sy, unit * (.119 if w > h else .137), .395))
        self.add_title(project["title"], w, h, split_after="需要")

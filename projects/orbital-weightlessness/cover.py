"""失重封面。头盔、手套与小球在两种画幅中保持完整。"""
import manimgx as m

from components.cover import CourseCover
from scenes.art import A, astronaut, ball, earth, group, p, ring, stars


class WeightlessCover(CourseCover):
    def draw_cover(self, project, w, h):
        self.add(stars(True).shift(m.DOWN * h * .33))
        unit = min(w, h)
        x, y = w * .47, -h * .61
        radius = unit * .42
        for k, color, width in [(1.09, "#23395F", 20), (1.05, "#417BC2", 12), (1.03, A, 6)]:
            self.add(ring(x, y, radius * k, color, width))
        self.add(earth(x, y, radius))
        body, arm, pivot = astronaut()
        arm.rotate(.02, about_point=pivot)
        actor = group(body, arm).rotate(-.32, about_point=m.ORIGIN)
        scene = group(actor, ball(1.57, .48, .225))
        scene.scale(min(.83 * w / scene.width, .54 * h / scene.height))
        self.add(scene.move_to(p(.035 * w if w > h else 0, (-.165 if w > h else -.13) * h)))
        self.add_title(project["title"], w, h, split_after="里的")

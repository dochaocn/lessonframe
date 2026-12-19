from components.cover import CourseCover
from components.astronomy import rim_stars
from components.drawing import plate
from scenes.art import poster


class Cover(CourseCover):
    def draw_cover(self, project, w, h):
        wide = w > h
        self.add(plate(0, 0, w, h, "#060F22"))
        self.add(rim_stars(True).shift([0, -h * 0.26, 0]))
        art = poster(wide)
        art.scale(
            min(
                w * (0.92 if wide else 1.15) / art.width,
                h * (0.80 if wide else 0.76) / art.height,
            )
        )
        self.add(
            art.move_to([w * 0.052 if wide else 0, -h * (0.153 if wide else 0.10), 0])
        )
        self.add_title(project["title"], w, h, split_after="银河看起来")

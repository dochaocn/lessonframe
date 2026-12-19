"""本集独立标题图。横幅偏右，竖幅居中，上方留足标题空间。"""

from scenes.figures import diagram

from components.astronomy import rim_stars
from components.cover import CourseCover
from components.drawing import p, plate


class Cover(CourseCover):
    def draw_cover(self, project, w, h):
        wide = w > h
        self.add(plate(0, 0, w, h, "#071128"), rim_stars(True).shift(p(0, -0.27 * h)))
        subject = diagram(2).illustration("left")
        subject.scale(
            min(
                w * (0.78 if wide else 0.87) / subject.width,
                h * (0.49 if wide else 0.53) / subject.height,
            )
        )
        self.add(
            subject.move_to(p(w * 0.057 if wide else 0, -h * (0.18 if wide else 0.116)))
        )
        self.add_title(project["title"], w, h, split_after="亮度和变亮周期，")

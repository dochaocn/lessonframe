from components.cover import CourseCover
from components.astronomy import rim_stars
from components.drawing import plate
from components.space_view import twilight


class Cover(CourseCover):
    def draw_cover(self, project, w, h):
        wide = w > h
        self.add(plate(0, 0, w, h, "#060F22"))
        self.add(rim_stars(True).shift([0, -h * 0.26, 0]))
        height = h * (.59 if wide else .66)
        self.add(twilight(0, (height-h)/2, w, height))
        self.add_title(project["title"], w, h, split_after="火星上的日落")

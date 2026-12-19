import manimgx as m

from components.astronomy import rim_stars
from components.cover import CourseCover
from components.drawing import arrow, dash, p, plate
from components.solar_art import photosphere
from components.spectrum import visible_band


class Cover(CourseCover):
    def draw_cover(self, project, w, h):
        wide = w > h
        self.add(plate(0, 0, w, h, "#060F22"), rim_stars(True).shift(p(0, -h * 0.27)))
        bands = m.Group()
        for y, coeff in ((0.68, 1), (-0.68, 1.05)):
            bands.add(visible_band(0, y, 7, 0.76))
            for n in (440, 500, 600):
                x = (n * coeff - 550) * 7 / 300
                bands.add(plate(x, y, 0.105, 0.763, "#040919"))
                if y > 0:
                    bands.add(
                        dash((x, 0.30), (x, -0.30), "#FFF6E6", 3, length=0.066),
                        arrow((x, 0), (x + n * 0.05 * 7 / 300, 0), "#FFBC4C", 5),
                    )
        bands.rotate(0.14 if wide else -0.15)
        if wide:
            art = m.Group(
                photosphere(-3.44, 0, 1.55, n=880), bands.move_to(p(1.98, -0.15))
            )
        else:
            art = m.Group(photosphere(0, 1.34, 1.76, n=880), bands.move_to(p(0, -1.87)))
        art.scale(min(w * 0.89 / art.width, h * (0.48 if wide else 0.56) / art.height))
        self.add(
            art.move_to(p(0.02 * w if wide else 0, -h * (0.19 if wide else 0.118)))
        )
        self.add_title(project["title"], w, h, split_after="整组谱线")

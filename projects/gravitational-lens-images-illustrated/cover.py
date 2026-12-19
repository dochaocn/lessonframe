from components.cover import CourseCover
from scenes.art import cover

class IllustratedCover(CourseCover):
    def draw_cover(self,project,w,h):
        cover(self,project,w,h)

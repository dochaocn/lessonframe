from components.cover import CourseCover
from components.astronomy import rim_stars
from scenes.episode import hero
class IllustratedCover(CourseCover):
    def draw_cover(self,project,w,h):
        self.add(rim_stars(True,seed=708))
        hero(self,w,h)
        self.add_title(project["title"],w,h)


import manimgx as m
from figures import diagram


class Lesson(m.Scene):
    def construct(self):
        diagram(4).play(self, __file__)

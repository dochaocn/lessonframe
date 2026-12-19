import manimgx as m
from art import teach


class Lesson(m.Scene):
    def construct(self):
        teach(self, 4)

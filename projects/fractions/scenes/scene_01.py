import manimgx as m

from components.classroom import ask_and_hold, title, watermark
from components.lesson import Shot, shots
from paper import QUESTION, papers, rule


class Divide(m.Scene):
    def construct(self):
        tracks = shots()
        shot = Shot(self, tracks["divide"])
        bases, seams, labels, half, fourth = papers()
        heading = title("把两条纸带平均分")
        self.add(watermark(), heading, rule())
        shot.play("paper", m.FadeIn(bases, shift=.15*m.UP))
        shot.play("split", m.LaggedStart(*(m.GrowFromCenter(s) for s in seams), lag_ratio=.22))
        shot.play("shade", m.FadeIn(half), m.FadeIn(fourth), m.FadeIn(labels))
        ask_and_hold(shot, heading, QUESTION, tracks["think"])

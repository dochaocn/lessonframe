"""两幕共用同一组纸带几何，方便比对镜头接缝。"""
import manimgx as m

from components.fractions import strip
from components.drawing import bar
from components.classroom import THEME, formula

QUESTION = "哪块更大？为什么？"
TOP, BOTTOM = 1.39, -0.08
HEIGHT = 1.03


def rule():
    return bar(0, 2.38, 11.5, .018, THEME.line)


def papers():
    bases, seams, labels = m.VGroup(), m.VGroup(), m.VGroup()
    pieces = []
    for y, n in [(TOP, 2), (BOTTOM, 4)]:
        base, cuts, piece = strip(-.9, y, n, height=HEIGHT)
        bases.add(*base)
        seams.add(*cuts)
        pieces.append(piece)
        labels.add(formula(r"\frac{1}{" + str(n) + "}", size=55)
                   .move_to([5.03, y, 0]))
    return bases, seams, labels, *pieces

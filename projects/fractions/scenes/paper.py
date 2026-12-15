"""两幕共用同一组纸带几何，方便比对镜头接缝。"""
import manimgx as m

from components.classroom import THEME, formula

QUESTION = "哪块更大？为什么？"
TOP, BOTTOM = 1.39, -0.08
HEIGHT = 1.03


def rule():
    return bar(0, 2.38, 11.5, .018, THEME.line)


def bar(x, y, w, h, c):
    return m.Rectangle(width=w, height=h, stroke_width=0, fill_color=c,
                       fill_opacity=1).move_to([x, y, 0])


def papers():
    bases, seams, labels = m.VGroup(), m.VGroup(), m.VGroup()
    for y, n in [(TOP, 2), (BOTTOM, 4)]:
        bases.add(bar(-0.9, y - 0.055, 9.60, HEIGHT, THEME.line))
        bases.add(bar(-0.9, y, 9.6, HEIGHT, THEME.surface))
        for i in range(1, n):
            seams.add(bar(-5.7 + 9.6 * i/n, y, 0.048, HEIGHT, THEME.background))
        labels.add(formula(r"\frac{1}{" + str(n) + "}", size=55)
                   .move_to([5.03, y, 0]))
    return (bases, seams, labels, bar(-3.3, TOP, 4.8, HEIGHT, THEME.primary),
            bar(-4.5, BOTTOM, 2.4, HEIGHT, THEME.primary))

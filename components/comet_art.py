"""Editable comet-tail layers drawn in a local frame; the nucleus is added by the caller."""
import math

import manimgx as m
from components.drawing import p, polyline

def tail_bundle(x, y, angle=0, size=1, *, dust=True, ion_color="#72DEEA", dust_color="#FFD580"):
    """Return a VGroup anchored at (x,y); angle is the anti-solar direction in radians.

    Ion geometry is narrow and almost straight. Optional dust curves outward in the
    local positive-Y direction. This illustrates a general contrast; it is not a
    physical simulation, and the real curvature side cannot be inferred from the API.
    """
    tail = m.VGroup()
    for index in range(10):
        v = index - 4.5
        points = [(.08, v*.025), (.58, v*.065), (1.28, v*.051),
                  (2.35, v*.038+math.sin(index)*.042), (3.15, v*.025)]
        tail.add(polyline(points, ion_color, 2.6-(index%3)*.34).set_stroke(opacity=.17+.036*index))
    if dust:
        for index in range(8):
            points = [(.22, 0), (.85, .20+index*.03), (1.54, .50+index*.055),
                      (2.18, .96+index*.086), (2.65, 1.35+index*.086)]
            tail.add(polyline(points, dust_color, 2).set_stroke(opacity=.20+.035*index))
    return tail.rotate(angle, about_point=p(0,0)).scale(size, about_point=p(0,0)).shift(p(x,y))

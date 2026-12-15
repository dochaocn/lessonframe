"""Time-independent, schematic geometry. This is not a GR ray tracer."""

import math

import numpy as np


def bezier(points, n=72):
    pts = np.asarray(points, float)
    u = np.linspace(0, 1, n)
    return sum(
        math.comb(len(pts) - 1, i) * ((1 - u) ** (len(pts) - 1 - i) * u**i)[:, None] * v
        for i, v in enumerate(pts)
    )


def disk_project(r, a, tilt):
    return (r * math.cos(a), r * math.sin(a) * tilt, 0)


def gain(angle, beta=0.45):
    # Qualitative directional proxy with relativistic Doppler factor.
    return (math.sqrt(1 - beta**2) / (1 - beta * math.cos(angle))) ** 3

"""二维示意轨迹。t 在 0 到 1 之间，按参数等分，不保证等弧长或物理时间。"""

import math

import manimgx as m
import numpy as np

from components.classroom import THEME
from components.drawing import line, polyline


def bezier(points, n=72):
    """按控制点生成包含两端的 n 个采样点，供 polyline 等图元使用。"""
    pts = np.asarray(points, float)
    if pts.ndim != 2 or len(pts) < 2 or n < 2:
        raise ValueError("贝塞尔曲线至少需要两个控制点和两个采样点")
    u = np.linspace(0, 1, n)
    return sum(
        math.comb(len(pts) - 1, i) * ((1 - u) ** (len(pts) - 1 - i) * u**i)[:, None] * v
        for i, v in enumerate(pts)
    )


def parametric(fn, c=THEME.primary, w=4, n=180):
    """fn(t) 返回 (x, y)，n 为折线段数。"""
    if n < 1:
        raise ValueError("采样段数必须为正")
    return polyline((fn(t) for t in np.linspace(0, 1, n + 1)), c, w)


def dashed_path(fn, n=52, c="#B6A4FF", *, w=2.6, fraction=0.58):
    """每一段只绘制前 fraction 的部分，整条轨迹保持同一参数区间。"""
    if n < 1 or not 0 < fraction <= 1:
        raise ValueError("段数必须为正，可见比例须在 (0, 1] 范围内")
    return m.VGroup(*(line(fn(i / n), fn((i + fraction) / n), c, w) for i in range(n)))

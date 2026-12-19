"""教学光谱。横轴按空气波长线性映射，颜色为屏幕近似色。"""

import manimgx as m
import numpy as np
from components.drawing import p


def visible_band(x, y, w, h, lines=(), *, emission=False):
    """400–700 nm。lines 是纳米序列。发射谱在暗底显示亮线。"""
    nm = np.linspace(400, 700, 1601)
    anchors = [400, 440, 475, 495, 530, 570, 590, 620, 660, 700]
    colors = np.array(
        [
            [91, 45, 179],
            [77, 79, 248],
            [46, 161, 255],
            [59, 225, 214],
            [87, 218, 117],
            [233, 229, 70],
            [255, 183, 51],
            [255, 96, 43],
            [241, 50, 58],
            [147, 30, 70],
        ]
    )
    rgb = np.stack([np.interp(nm, anchors, c) for c in colors.T], axis=-1)
    mask = np.zeros(len(nm), bool)
    for wave in lines:
        if not 400 <= wave <= 700:
            raise ValueError("波长需在 400 至 700 纳米之间")
        mask |= abs(nm - wave) < 1.25
    rgb[~mask if emission else mask] = [6, 11, 25]
    pixels = np.full((max(1, round(len(nm) * h / w)), len(nm), 4), 255, np.uint8)
    pixels[:, :, :3] = rgb
    image = m.ImageMobject(pixels)
    image.width = w
    return image.move_to(p(x, y))

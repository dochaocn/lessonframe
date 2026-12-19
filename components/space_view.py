"""观测示意。位置和半径均为场景单位。"""

import manimgx as m
import numpy as np
from components.drawing import p, disc, polyline


def star_point(x, y, r=0.075, color="#9BE8FF"):
    """星点含柔光，r 为中央亮斑半径，亮度非测光值。"""
    return m.VGroup(
        *(
            disc(x, y, color, r * k).set_fill(opacity=a)
            for k, a in [(3.2, 0.08), (2, 0.19), (1, 0.96)]
        ),
        disc(x, y, "#FFFFEE", r * 0.52),
    )


def crater_profile(x, y, r, depth=0.77, rim=0.23, color="#F8DBAD"):
    """基线 y，坑缘位于 x±r。可独立调整坑深与坑缘高度。"""
    t = np.linspace(-1.65, 1.65, 101)
    z = (
        rim * np.exp(-(((abs(t) - 1) / 0.17) ** 2))
        - depth * np.maximum(0, 1 - t**2) ** 1.45
    )
    return polyline(list(zip(x + r * t, y + z)), color, 5)


def twilight(x, y, w, h, *, mars=True):
    """中心 (x,y)，日轮中心在 y-0.12h。地球与火星色彩示意，非实测色度。"""
    nx = 960
    ny = round(nx * h / w)
    v, u = np.mgrid[0:ny, 0:nx]
    a, b = (u / nx - 0.5) * w / h, v / ny - 0.62
    d = np.hypot(a, b)
    base = np.array([115, 59, 58] if mars else [37, 48, 101])
    horizon = np.array([253, 179, 110] if mars else [255, 104, 43])
    t = np.clip(v / ny / 0.81, 0, 1)[..., None]
    rgb = base * (1 - t) + horizon * t
    glow = np.exp(-((d / 0.32) ** 2))[..., None]
    rgb = rgb * (1 - glow) + np.array([77, 161, 253] if mars else [255, 198, 75]) * glow
    rgb += np.exp(-((d / 0.114) ** 2))[..., None] * [157, 119, 68]
    rgb[d < 0.047] = [255, 250, 221]
    for k, col in enumerate(
        ([117, 59, 50], [77, 37, 39], [32, 24, 36])
        if mars
        else ([81, 49, 76], [39, 40, 71], [17, 24, 43])
    ):
        ridge = (
            0.16
            + 0.074 * k
            + 0.033 * np.sin(7 * a + k * 4)
            + 0.009 * np.cos(23 * a + k)
            + 0.004 * np.sin(84 * a)
        )
        rgb[b > ridge] = col
    pixels = np.full((ny, nx, 4), 255, np.uint8)
    pixels[:, :, :3] = np.clip(rgb, 0, 255)
    image = m.ImageMobject(pixels)
    image.width = w
    return image.move_to(p(x, y))

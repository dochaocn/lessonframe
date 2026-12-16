"""等分纸带。底条、分割线与选中区域可独立播放动画。"""

import manimgx as m

from components.classroom import THEME
from components.drawing import bar


def strip(x, y, parts, selected=1, *, width=9.6, height=1.03):
    """以 (x, y) 为中心。返回底条、分割线组和从左起的涂色块。"""
    if not (
        type(parts) is int
        and type(selected) is int
        and 1 <= selected <= parts
        and width > 0
        and height > 0
    ):
        raise ValueError("需要正宽高及 1 ≤ 选中份数 ≤ 总份数的整数份数")
    base = m.VGroup(
        bar(x, y - 0.055, width, height, THEME.line), bar(x, y, width, height, THEME.surface)
    )
    left = x - width / 2
    seams = m.VGroup(
        *(bar(left + width * i / parts, y, 0.048, height, THEME.background) for i in range(1, parts))
    )
    span = width * selected / parts
    return base, seams, bar(left + span / 2, y, span, height, THEME.primary)

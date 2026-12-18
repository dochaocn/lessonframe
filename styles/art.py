"""工程画风。制作工具传入工程字典，场景和封面读取本次渲染环境。"""

import os

LOCAL = "本地风格"
DIMENSIONAL = "立体插画"
CHOICES = (LOCAL, DIMENSIONAL)


def art_style(project=None):
    """旧工程和直接运行 ManimGX 时默认使用本地风格。"""
    value = (
        os.environ.get("VIDEO_ART_STYLE", LOCAL)
        if project is None
        else project.get("art_style", LOCAL)
    )
    if value not in CHOICES:
        raise ValueError(f"未知画风 {value!r}，请选择{'或'.join(CHOICES)}")
    return value


def material_fill(shape, color, *, shades=None, opacity=1, direction=(0.45, -1, 0)):
    """复用轮廓和动画。可指定立体插画的亮面、固有色和暗面色阶。"""
    fill = shades if shades is not None and art_style() == DIMENSIONAL else color
    shape.set_fill(fill, opacity=opacity)
    if isinstance(fill, list):
        shape.set_sheen_direction(direction)
    return shape

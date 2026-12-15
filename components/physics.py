"""二维受力和测量示意。长度均用场景单位，力以牛顿计。"""
import manimgx as m

from components.classroom import THEME, reading, text


def force_arrow(origin, direction, newtons, scale, label, *, color=None):
    """方向独立于大小，同图传入相同的 scale（场景单位 / N）。"""
    x, y, z = origin
    dx, dy = direction[:2]
    length = (dx**2 + dy**2)**.5
    if length == 0 or newtons <= 0 or scale <= 0:
        raise ValueError("受力箭头需要非零方向、正的力和比例尺")
    unit = m.RIGHT * (dx / length) + m.UP * (dy / length)
    end = unit * (newtons * scale) + [x, y, z]
    color = color or THEME.primary
    arrow = m.Arrow(origin, end, buff=0, stroke_width=7, color=color)
    name = text(label, size=THEME.label, color=color).next_to(arrow, unit, buff=.16)
    return m.VGroup(arrow, name)


def force_meter(newtons):
    """数字测力计，返回外壳和可独立更新的读数组。"""
    case = m.RoundedRectangle(width=2.5, height=1.1, corner_radius=.15, stroke_width=3,
                              color=THEME.primary, fill_color=THEME.surface, fill_opacity=1)
    display = reading(newtons, "N").move_to(case.get_center())
    return m.VGroup(case, display)


def tank(width, depth, *, water_color="#248AC5"):
    """原点在水面中点，敞口水槽，按深度画等距分格。"""
    x = width / 2
    water = m.Rectangle(width=width, height=depth, stroke_width=0, fill_color=water_color,
                        fill_opacity=.38).shift(m.DOWN * depth / 2)
    rim = m.VMobject(color=THEME.muted, stroke_width=4)
    rim.set_points_as_corners([[-x, .24, 0], [-x, -depth, 0], [x, -depth, 0], [x, .24, 0]])
    surface = m.Line([-x, 0, 0], [x, 0, 0], color=THEME.primary, stroke_width=4)
    ticks = [m.Line([-x, -depth*i/10, 0], [-x+(.28 if i == 5 else .14), -depth*i/10, 0],
                    color=THEME.muted, stroke_width=2) for i in range(1, 10)]
    return m.VGroup(water, rim, surface, *ticks)

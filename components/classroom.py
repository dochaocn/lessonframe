"""在场景模块顶层设置背景，在 construct 内按本轮实际画幅排版。"""
import os

import manimgx as m

from components.lesson import hold_question
from styles.classroom import layout_for, theme_for

THEME = theme_for(os.environ.get("VIDEO_STYLE"))
m.config.background_color = THEME.background


def text(value, *, size=None, color=None):
    return m.Text(value, font=THEME.font, font_size=size or THEME.body, color=color or THEME.ink)


def watermark():
    """视频暂不显示水印。恢复时取消下一行的注释。"""
    # return _watermark_label()
    return m.Group()


def _watermark_label():
    """左下角常驻水印，左缘对齐安全边距，在字幕区下方的留白中垂直居中。"""
    w, h = m.config.frame_width, m.config.frame_height
    layout = layout_for(w, h)
    mark = text("LF实验室 / DOCHAO", size=17, color=THEME.primary)
    x = (layout.margin - .5) * w + mark.width / 2
    y = -layout.captions[1] * h / 2
    return mark.move_to([x, y, 0])


def title(value):
    w, h = m.config.frame_width, m.config.frame_height
    layout = layout_for(w, h)
    top, bottom = layout.title
    heading = text(value, size=THEME.heading)
    if heading.width > w * (1 - 2 * layout.margin) or heading.height > h * (bottom - top):
        raise ValueError(f"标题超出安全区，请精简或重新断行：{value}")
    return heading.move_to([0, (.5 - (top + bottom) / 2) * h, 0])


def formula(tex, *, size=None, color=None):
    return m.MathTex(tex, font_size=size or THEME.math, color=color or THEME.ink)


def reading(value, unit, *, decimals=1, color=None, size=None):
    """数值右缘固定在原点，单位单独绘制。移动整个组后仍可原地更新。"""
    size = size or THEME.math
    number = m.DecimalNumber(value, num_decimal_places=decimals, font_size=size,
                             color=color or THEME.primary, edge_to_fix=m.RIGHT,
                             group_with_commas=False)
    number.shift(-number.get_right())
    suffix = text(unit, size=size * .72, color=color or THEME.primary).next_to(number, m.RIGHT, buff=.14)
    return m.VGroup(number, suffix)


def change_reading(display, value_at):
    """value_at 接收 0～1 的进度，可与同一 play 内的物体共享运动曲线。"""
    return m.UpdateFromAlphaFunc(display[0], lambda number, t: number.set_value(value_at(t)))


def ask_and_hold(shot, heading, question, pause, action_id="question"):
    """课堂练习模板的前半段。题目读完后原地停留，后续镜头再演示答案。"""
    prompt = title(question)
    shot.play(action_id, m.Succession(m.FadeOut(heading), m.FadeIn(prompt)))
    shot.finish()
    hold_question(shot.scene, pause)

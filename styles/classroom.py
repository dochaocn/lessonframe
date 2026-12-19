"""场景和 FFmpeg 共用的设计参数。这里不要导入渲染引擎。"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Theme:
    background: str
    ink: str
    muted: str
    primary: str
    accent: str
    surface: str
    line: str
    overlap: str
    hatch: str
    font: str = "PingFang SC"
    heading: int = 48
    body: int = 34
    label: int = 28
    math: int = 48


LIGHT = Theme("#F8FAFC", "#172B43", "#475569", "#115E59", "#9A3412", "#DCE6ED", "#BDCEDC",
              "#23978D", "#CEF8EF")
DARK = Theme("#000000", "#F1F5F9", "#B6C5D8", "#5EEAD4", "#FCD34D", "#16344A", "#425D75",
             "#2C9D9A", "#115E59")


def theme_for(style):
    # 旧工程允许自由描述风格，原有自绘场景仍按自己的配色渲染。
    return DARK if style == "dark" else LIGHT


@dataclass(frozen=True)
class Layout:
    """边距为画宽比例，纵区间从画面上缘向下量。"""
    margin: float
    title: tuple[float, float]
    demo: tuple[float, float]
    captions: tuple[float, float]

    def subtitle_style(self, aspect, theme):
        # SRT 经 libass 使用 288 高的逻辑画布，底部留一点描边余量。
        size = round(19 * min(1, aspect), 2)
        bottom = round(288 * (1 - self.captions[1])) + 2
        def ass_color(rgb):
            return "&H00" + rgb[5:7] + rgb[3:5] + rgb[1:3]

        return (f"FontName={theme.font},FontSize={size},PrimaryColour={ass_color(theme.ink)},"
                f"Outline=0.9,OutlineColour={ass_color(theme.background)},"
                f"Shadow=0,MarginV={bottom},Alignment=2")


def layout_for(width, height):
    if width < height:
        return Layout(.08, (.07, .19), (.22, .71), (.74, .88))
    if width == height:
        return Layout(.07, (.06, .18), (.21, .74), (.77, .93))
    return Layout(.06, (.06, .17), (.20, .76), (.79, .94))

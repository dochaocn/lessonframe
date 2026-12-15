"""中文渲染冒烟测试：渲染一帧并用像素统计确认 CJK 字形被绘制。"""
from pathlib import Path

import manimgx as m

HERE = Path(__file__).parent


def probe():
    scene = m.Scene()
    saved = []

    def sink(frame):
        px = frame.pixels()  # RGBA bytes
        arr = __import__("numpy").frombuffer(px, dtype=__import__("numpy").uint8).reshape(px.__len__() // 4, 4)
        # 统计非背景像素与彩色像素
        nonbg = (arr[:, :3].sum(axis=1) > 30).sum()
        saved.append(nonbg)

    class CJK(m.Scene):
        def construct(self):
            t = m.Text("黑洞事件视界引力透镜", font_size=64, color=m.WHITE)
            self.add(t)
            self.wait(0.5)

    film = CJK().render(frames=sink)
    print("non-bg pixel samples:", saved)
    print("OK" if saved and saved[-1] > 500 else "FAIL: CJK may be tofu")


if __name__ == "__main__":
    probe()
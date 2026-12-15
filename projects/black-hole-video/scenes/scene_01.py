import manimgx as m
from visuals import GOLD, MUTED, ORANGE, Base, photo, tx

from components.lesson import Shot, shots


class Ch01(Base):
    idx = 1
    title = "为什么黑洞的照片长这样？"

    def construct(self):
        self.setup_ui()
        tracks = shots()
        shot = Shot(self, tracks["photo"])
        raw = photo(6.3, 0, 0.27)
        self.add(
            raw,
            tx(
                "M87*   /   2019 年公布  ·  图像：EHT Collaboration",
                0,
                -2.20,
                20,
                MUTED,
            ),
        )
        shot.play("zoom", raw.animate.scale(1.11))
        shot.play("shadow", m.FadeIn(self.mark("中央暗区", (-4.78, 1.24), (0, 0.49))))
        shot.play(
            "ring", m.FadeIn(self.mark("发光圆环", (4.76, 1.27), (0.47, 0.42), GOLD))
        )
        shot.play(
            "bright",
            m.FadeIn(self.mark("一侧更亮", (4.63, -1.25), (0.06, -0.01), ORANGE)),
        )
        shot.finish()

import manimgx as m
from visuals import CYAN, GOLD, MUTED, ORANGE, WHITE, Base, disk, p, photo, tx

from components.lesson import Shot, shots


class Ch07(Base):
    idx = 7
    title = "从示意图回到真实观测"

    def construct(self):
        self.setup_ui()
        tracks = shots()
        shot = Shot(self, tracks["observation"])
        art = disk(0.48, True).scale(0.86).move_to(p(-3.65, 0.05))
        obs = photo(7.1, 3.50, 0.22)
        self.add(
            obs,
            art,
            tx("教学示意", -3.65, 2.03, 24, GOLD),
            tx("M87*   /   射电观测", 3.65, 2.03, 23, CYAN),
            tx("EHT Collaboration", 3.65, -1.99, 18, MUTED),
        )
        shot.play(
            "shadow", m.FadeIn(self.mark("黑洞阴影", (1.58, -1.39), (3.52, 0.46), CYAN))
        )
        shot.play(
            "ring", m.FadeIn(self.mark("发光物质", (5.71, 1.53), (3.8, 0.18), GOLD))
        )
        shot.play(
            "radio", m.FadeIn(tx("全球射电望远镜数据重建", -3.65, -1.7, 22, MUTED))
        )
        shot.play("color", m.FadeIn(tx("橙色代表辐射强弱", 3.65, -2.42, 18, ORANGE)))
        shot.play(
            "close",
            m.FadeOut(art),
            m.FadeIn(tx("看不见内部，\n却能读懂周围的光。", -3.65, 0.4, 37, WHITE)),
        )
        shot.finish()

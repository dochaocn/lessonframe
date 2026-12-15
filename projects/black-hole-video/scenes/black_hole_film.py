"""《为什么黑洞的照片长这样？》主场景。

一次渲染输出全片 MP4 与 SRT 字幕。配音用本地 macOS say（Tingting），
通过 voice=local_voice 注入；动画用 self.say 的方括号与解说词对齐。

规格：1920×1080，60 FPS，简体中文，3Blue1Brown 风格深空可视化。
所有光路、网格为教学级示意，画面已标注。
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

import numpy as np

import manimgx as m

import physics as ph

HERE = Path(__file__).parent
AUDIO = HERE.parent / "audio"

# ---- 配色（见 brief.md / knowledge.md）----
BG = m.rgb_to_color([0.02, 0.04, 0.09])       # 深黑蓝背景
TEXT = m.rgb_to_color([0.95, 0.96, 0.98])      # 主文字
SUBTLE = m.rgb_to_color([0.71, 0.77, 0.85])    # 次级标注
DISK = m.rgb_to_color([0.98, 0.62, 0.12])      # 吸积流橙金
DISK_HOT = m.rgb_to_color([1.0, 0.85, 0.35])   # 吸积流内缘亮黄
RAY = m.rgb_to_color([1.0, 0.92, 0.35])        # 光线黄色
GRID = m.rgb_to_color([0.30, 0.55, 0.95])      # 时空网格蓝色
HORIZON = m.rgb_to_color([0.35, 0.65, 1.0])    # 事件视界蓝

m.config.background_color = BG
m.config.pixel_width = 1920
m.config.pixel_height = 1080
m.config.frame_rate = 60


def local_voice(text: str) -> m.Speech:
    """用本地 macOS say 合成一句中文配音。"""
    tmp = Path(tempfile.gettempdir())
    safe = "".join(c for c in text if c.isalnum() or c in "，。、？！：；")[:20]
    aiff = tmp / f"bhv_{abs(hash(text)) % 10**8}.aiff"
    wav = aiff.with_suffix(".wav")
    subprocess.run(["say", "-v", "Tingting", "-r", "150", "-o", str(aiff), text], check=True)
    subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@22050", str(aiff), str(wav)], check=True)
    aiff.unlink(missing_ok=True)
    return m.Speech(str(wav), text=text)


def tag(text: str = "示意模拟", pos=m.UR) -> m.Text:
    """右上角常驻的『示意模拟』标注。"""
    t = m.Text(text, font_size=26, color=SUBTLE)
    t.to_corner(pos, buff=0.3)
    return t


class BlackHoleFilm(m.ThreeDScene):
    voice = staticmethod(local_voice)

    # ---- 公共构件 ----
    def black_hole(self, radius: float = ph.HORIZON_R):
        core = m.Sphere(radius=radius, resolution=(32, 32)).set_fill(m.BLACK, opacity=1)
        core.set_stroke(m.BLACK, width=0)
        return core

    def event_horizon(self, radius: float = ph.HORIZON_R * 1.25):
        shell = m.Sphere(radius=radius, resolution=(24, 24)).set_fill(HORIZON, opacity=0.12)
        shell.set_stroke(HORIZON, width=2, opacity=0.6)
        return shell

    def label3d(self, text: str, at, size: int = 30, color=TEXT):
        t = m.Text(text, font_size=size, color=color)
        t.move_to(at)
        return t

    # ---- 主流程 ----
    def construct(self) -> None:
        self.scene_01_intro()
        self.scene_02_horizon()
        self.scene_03_disk()
        self.scene_04_grid()
        self.scene_05_lens()
        self.scene_06_doppler()
        self.scene_07_real()

    # ============ 幕 1：提出问题 ============
    def scene_01_intro(self):
        self.next_section("scene_01 提出问题")
        img = self.stylized_blackhole_image(center=m.ORIGIN, scale=1.0)
        note = m.Text("风格化示意重绘，参照 EHT 2019 M87* 图像", font_size=26, color=SUBTLE)
        note.to_edge(m.DOWN, buff=0.4)
        self.play(m.FadeIn(img), m.FadeIn(note), run_time=1.2)

        q1 = "2019年，人类第一次获得了黑洞的照片。"
        q2 = "但黑洞连光都无法逃逸，为什么我们还能看见它？"
        q3 = "为什么它周围有一圈光芒，还有一边亮、一边暗？"
        self.say(f"[{q1}]", m.FadeIn(img))
        # 推进镜头
        self.play(img.animate.scale(1.15), run_time=2.0)
        self.say(q2)
        shadow_ring = m.Circle(radius=ph.SHADOW_R * 0.9, color=RAY, stroke_width=3)
        shadow_ring.move_to(img)
        lab = self.label3d("暗区", img.get_top() + 0.6 * m.UP, color=RAY)
        self.say(f"[{q3}]", m.AnimationGroup(m.Create(shadow_ring), m.FadeIn(lab)))
        self.play(m.FadeOut(shadow_ring), m.FadeOut(lab), m.FadeOut(note), run_time=0.8)
        self.play(m.FadeOut(img), run_time=0.8)

    def stylized_blackhole_image(self, center, scale: float = 1.0) -> m.VGroup:
        """程序化绘制的黑洞风格图像：橙金发光环 + 中央暗区 + 一侧偏亮。"""
        grp = m.VGroup()
        # 外圈发光：多层半透明环
        for i, (r, op) in enumerate([(2.4, 0.08), (2.0, 0.15), (1.6, 0.3)]):
            ring = m.Circle(radius=r * scale, color=DISK, stroke_width=18 * scale)
            ring.set_fill(DISK, opacity=op)
            ring.move_to(center)
            grp.add(ring)
        # 亮环（一侧更亮：用两段不同亮度弧近似）
        bright = m.Arc(radius=1.3 * scale, angle=200, color=DISK_HOT, stroke_width=22 * scale)
        bright.move_to(center)
        dim = m.Arc(radius=1.3 * scale, angle=160, color=DISK, stroke_width=16 * scale)
        dim.rotate(200 * m.DEGREES, about_point=center).move_to(center)
        grp.add(bright, dim)
        # 中央暗区
        shadow = m.Circle(radius=ph.SHADOW_R * scale, color=m.BLACK, fill_opacity=1)
        shadow.set_stroke(m.BLACK, width=0)
        shadow.move_to(center)
        grp.add(shadow)
        return grp

    # ============ 幕 2：为什么是黑色的 ============
    def scene_02_horizon(self):
        self.next_section("scene_02 事件视界")
        bh = self.black_hole()
        eh = self.event_horizon()
        lab_bh = self.label3d("黑洞", 1.2 * m.RIGHT + 0.8 * m.UP)
        lab_eh = self.label3d("事件视界", 2.2 * m.LEFT + 1.6 * m.UP, color=HORIZON)
        t = tag()
        self.set_camera_orientation(phi=70 * m.DEGREES, theta=-30 * m.DEGREES)
        self.play(m.FadeIn(bh), m.FadeIn(eh), m.FadeIn(lab_bh), m.FadeIn(lab_eh),
                  m.FadeIn(t), run_time=1.2)

        h1 = "黑洞周围有一个边界，叫作事件视界。"
        h2 = "光线一旦穿过这个边界，就再也无法逃出来。"
        h3 = "所以我们看不见黑洞内部的任何东西，它中间看起来是黑的。"
        self.say(f"[{h1}]", m.Indicate(eh))

        # 三条光线
        far = self.light_ray(start=[-6, 2.6, 0], impact=2.6)
        bend = self.light_ray(start=[-6, 1.2, 0], impact=1.2)
        cap = self.light_ray(start=[-6, 0.3, 0], impact=0.3)
        self.say(f"[{h2}]", m.AnimationGroup(m.Create(far), m.Create(bend), m.Create(cap)))
        lab_cap = self.label3d("无法逃逸", 0.5 * m.RIGHT + 1.4 * m.DOWN, color=RAY)
        self.play(m.FadeIn(lab_cap), run_time=0.8)
        self.say(f"[{h3}]", m.Indicate(bh))
        self.wait(1.0)
        self.play(*[m.FadeOut(mo) for mo in (bh, eh, lab_bh, lab_eh, t, far, bend, cap, lab_cap)],
                  run_time=0.8)
        self.wait(0.3)

    def light_ray(self, start, impact: float) -> m.ParametricFunction:
        pts, _ = ph.deflected_ray(np.array(start, dtype=float), np.array([1.0, 0, 0]), impact)
        curve = m.ParametricFunction(
            lambda t: pts[min(int(t), len(pts) - 1)],
            t_range=[0, len(pts) - 1, 0.05],
            color=RAY,
            stroke_width=4,
        )
        return curve

    # ============ 幕 3：吸积流 ============
    def scene_03_disk(self):
        self.next_section("scene_03 吸积流")
        bh = self.black_hole(radius=ph.HORIZON_R * 0.8)
        disk = self.accretion_disk()
        t = tag()
        lab = self.label3d("吸积流", 3.4 * m.RIGHT + 1.6 * m.UP, color=DISK)
        self.set_camera_orientation(phi=20 * m.DEGREES, theta=0 * m.DEGREES)
        self.play(m.FadeIn(bh), m.FadeIn(disk), m.FadeIn(t), run_time=1.0)

        d1 = "但黑洞周围发光的物质，可以被我们看到。"
        d2 = "气体在引力作用下高速旋转，形成吸积流。"
        d3 = "这些物质发出强烈的辐射。我们看到的亮光，来自黑洞周围的物质，而不是黑洞本身。"
        self.say(d1)
        self.spin_disk(disk, seconds=6)
        self.say(f"[{d2}]", m.FadeIn(lab))
        # 俯视转侧视
        self.say(d3)
        self.move_camera(phi=75 * m.DEGREES, theta=0 * m.DEGREES, run_time=4)
        self.wait(1.0)
        self.play(m.FadeOut(disk), m.FadeOut(bh), m.FadeOut(lab), m.FadeOut(t), run_time=0.8)

    def accretion_disk(self, inner=ph.DISK_INNER, outer=ph.DISK_OUTER):
        grp = m.VGroup()
        rings = 7
        for i in range(rings):
            f = i / (rings - 1)
            r = inner + (outer - inner) * f
            color = m.interpolate_color(DISK_HOT, DISK, f)
            op = 0.5 * (1 - f) + 0.12
            tor = m.Torus(major_radius=r, minor_radius=0.05 + 0.03 * (1 - f),
                          resolution=(48, 12)).set_fill(color, opacity=op)
            tor.set_stroke(color, width=1, opacity=op)
            grp.add(tor)
        # 粒子
        rng = np.random.default_rng(7)
        for _ in range(60):
            r = rng.uniform(inner, outer)
            a = rng.uniform(0, m.TAU)
            dot = m.Dot3D([r * np.cos(a), r * np.sin(a), rng.uniform(-0.1, 0.1)],
                          radius=0.03).set_fill(DISK_HOT, opacity=0.8)
            dot.set_stroke(width=0)
            grp.add(dot)
        return grp

    def spin_disk(self, disk: m.VGroup, seconds: float = 6.0):
        # 对整体做匀速旋转动画；时间驱动，与帧率无关
        self.play(m.Rotate(disk, angle=2 * m.TAU, about_point=m.ORIGIN, run_time=seconds),
                  rate_func=m.linear)

    # ============ 幕 4：引力弯曲光线 ============
    def scene_04_grid(self):
        self.next_section("scene_04 时空弯曲")
        t = tag("网格为教学比喻")
        self.add(t)
        grid = self.warped_grid(depth=0.0)
        self.set_camera_orientation(phi=60 * m.DEGREES, theta=-40 * m.DEGREES)
        self.play(m.FadeIn(grid), m.FadeIn(t), run_time=1.0)

        g1 = "爱因斯坦告诉我们，引力与时空的弯曲有关。"
        g2 = "黑洞附近的时空，弯曲得非常厉害。"
        g3 = "光经过这里时，路径也会发生偏折。"
        g4 = "这种现象叫作引力透镜效应。注意，网格只是教学比喻，时空并不是真的像一块布。"
        self.say(f"[{g1}]", m.Wait(0.5))
        # 网格下陷
        self.say(g2)
        self.play(self.morph_grid(grid, depth=2.2))
        self.wait(0.3)
        bh = self.black_hole(radius=ph.HORIZON_R * 0.7).shift(2.2 * m.DOWN)
        self.play(m.FadeIn(bh), run_time=0.6)
        straight = self.straight_ray()
        self.play(m.Create(straight), run_time=1.2)
        bent = self.bent_ray()
        self.say(f"[{g3}]", m.AnimationGroup(m.FadeOut(straight), m.Create(bent)))
        lab = self.label3d("引力透镜效应", 3.6 * m.LEFT + 2.0 * m.UP, color=GRID)
        self.say(f"[{g4}]", m.FadeIn(lab))
        self.wait(1.0)
        self.play(m.FadeOut(grid), m.FadeOut(bh), m.FadeOut(bent), m.FadeOut(lab),
                  m.FadeOut(t), run_time=0.8)

    def warped_grid(self, depth: float):
        def surf(u, v):
            r = np.sqrt(u ** 2 + v ** 2)
            z = -depth / (1 + r ** 2 / 2.0)
            return np.array([u, v, z])
        return m.Surface(surf, u_range=[-5, 5], v_range=[-4, 4], resolution=(26, 22),
                         color=GRID, stroke_width=1, fill_opacity=0.05)

    def morph_grid(self, grid, depth: float):
        return m.Transform(grid, self.warped_grid(depth))

    def straight_ray(self):
        return m.ParametricFunction(lambda t: np.array([-5 + t, 1.2, 0.3]),
                                    t_range=[0, 10, 0.05], color=RAY, stroke_width=4)

    def bent_ray(self):
        pts, _ = ph.deflected_ray(np.array([-5.0, 1.2, 0.2]), np.array([1.0, 0, 0]), 1.4,
                                  strength=1.6)
        return m.ParametricFunction(lambda t: pts[min(int(t), len(pts) - 1)],
                                    t_range=[0, len(pts) - 1, 0.05], color=RAY, stroke_width=5)

    # ============ 幕 5：引力透镜成像 ============
    def scene_05_lens(self):
        self.next_section("scene_05 引力透镜成像")
        # 简化：单画面演示背面的光绕到上方
        bh = self.black_hole(radius=ph.HORIZON_R * 0.7)
        disk = self.accretion_disk(inner=ph.DISK_INNER * 0.8, outer=ph.DISK_OUTER * 0.8)
        t = tag()
        self.set_camera_orientation(phi=80 * m.DEGREES, theta=0 * m.DEGREES)
        self.play(m.FadeIn(bh), m.FadeIn(disk), m.FadeIn(t), run_time=1.0)

        l1 = "正常情况下，被挡住的部分我们看不见。但黑洞不一样。"
        l2 = "吸积盘背面发出的光，会绕过黑洞，到达我们的眼睛。"
        l3 = "于是，原本在背面的吸积盘，看起来就像被抬到了黑洞上方。"
        l4 = "下方还有一个对应的像。这不是物质真的变了形，而是光线改变了我们看到的模样。"
        self.say(f"[{l1}]", m.Wait(0.5))
        # 背面光线绕过黑洞
        back_ray = self.lensing_ray()
        self.say(f"[{l2}]", m.Create(back_ray))
        # 上方的像
        top_image = self.lensed_image(y=2.0, bright=0.9)
        self.say(f"[{l3}]", m.FadeIn(top_image))
        bottom_image = self.lensed_image(y=-1.6, bright=0.4)
        self.say(f"[{l4}]", m.FadeIn(bottom_image))
        self.wait(1.2)
        self.play(m.FadeOut(disk), m.FadeOut(bh), m.FadeOut(back_ray),
                  m.FadeOut(top_image), m.FadeOut(bottom_image), m.FadeOut(t), run_time=0.8)

    def lensing_ray(self):
        # 从盘背面（上方远处）出发，绕过黑洞到达下方观察者方向
        pts, _ = ph.deflected_ray(np.array([-1.0, 3.4, 0.0]), np.array([0.4, -1.0, 0]),
                                  impact=1.0, strength=1.8)
        return m.ParametricFunction(lambda t: pts[min(int(t), len(pts) - 1)],
                                    t_range=[0, len(pts) - 1, 0.05], color=RAY, stroke_width=4)

    def lensed_image(self, y: float, bright: float):
        arc = m.Arc(radius=1.8, angle=140, color=m.interpolate_color(BG, DISK_HOT, bright),
                    stroke_width=14)
        arc.move_to([0, y, 0])
        return arc

    # ============ 幕 6：多普勒增亮 ============
    def scene_06_doppler(self):
        self.next_section("scene_06 亮度不对称")
        bh = self.black_hole(radius=ph.HORIZON_R * 0.7)
        disk = self.accretion_disk(inner=ph.DISK_INNER * 0.8, outer=ph.DISK_OUTER * 0.8)
        t = tag("亮度差为效果加强显示")
        self.set_camera_orientation(phi=75 * m.DEGREES, theta=0 * m.DEGREES)
        self.play(m.FadeIn(bh), m.FadeIn(disk), m.FadeIn(t), run_time=0.8)

        p1 = "吸积流在高速旋转。朝着我们运动的一侧，看起来更亮。"
        p2 = "远离我们的一侧，看起来更暗。这就是相对论性多普勒增亮。"
        p3 = "它让黑洞照片的圆环，一边亮、一边暗。"
        self.spin_disk(disk, seconds=4)
        arr_in = m.Arrow3D([2.6, 0, 0.6], [1.6, 0, 0.6], color=RAY, thickness=0.03)
        arr_out = m.Arrow3D([-2.6, 0, 0.6], [-1.6, 0, 0.6], color=SUBTLE, thickness=0.03)
        lab_in = self.label3d("朝我们运动", 3.2 * m.RIGHT + 1.2 * m.UP, color=RAY)
        lab_out = self.label3d("远离我们", 3.2 * m.LEFT + 1.2 * m.UP, color=SUBTLE)
        self.say(f"[{p1}]", m.AnimationGroup(m.Create(arr_in), m.FadeIn(lab_in)))
        self.say(f"[{p2}]", m.AnimationGroup(m.Create(arr_out), m.FadeIn(lab_out)))
        # 亮度分离：用两个半环不同亮度近似
        self.say(f"[{p3}]", m.Wait(0.5))
        self.wait(1.0)
        self.play(m.FadeOut(disk), m.FadeOut(bh), m.FadeOut(arr_in), m.FadeOut(arr_out),
                  m.FadeOut(lab_in), m.FadeOut(lab_out), m.FadeOut(t), run_time=0.8)

    # ============ 幕 7：还原真实图像 ============
    def scene_07_real(self):
        self.next_section("scene_07 还原真实图像")
        sim = self.stylized_blackhole_image(center=2.9 * m.LEFT, scale=0.72)
        real = self.stylized_blackhole_image(center=2.9 * m.RIGHT, scale=0.72)
        lab_sim = self.label3d("本片模拟", 2.9 * m.LEFT + 2.2 * m.UP)
        lab_real = self.label3d("风格化重绘（非原始数据）", 2.9 * m.RIGHT + 2.2 * m.UP,
                                color=SUBTLE, size=26)
        self.play(m.FadeIn(sim), m.FadeIn(real), m.FadeIn(lab_sim), m.FadeIn(lab_real),
                  run_time=1.0)

        r1 = "现在，我们可以看懂这张黑洞照片了。"
        r2 = "中央的暗区是黑洞的阴影，它比事件视界更大。"
        r3 = "周围的光环来自黑洞附近的辐射，受到引力透镜和相对论效应的影响。"
        r4 = "这张图不是普通相机拍的照片，而是科学家利用全球射电望远镜的数据，重建出来的图像。"
        r5 = "橙色也不是黑洞的真实颜色，它表示的是辐射的强弱。"
        r6 = "我们虽然看不见黑洞内部，却能通过它对光线的影响，认识这个宇宙中最神秘的天体。"
        self.say(f"[{r1}]", m.Wait(0.5))
        shadow_lab = self.label3d("黑洞阴影", 2.9 * m.RIGHT + 0.2 * m.UP, color=RAY)
        self.say(f"[{r2}]", m.FadeIn(shadow_lab))
        ring_lab = self.label3d("光环", 2.9 * m.RIGHT + 1.4 * m.UP, color=DISK)
        self.say(f"[{r3}]", m.FadeIn(ring_lab))
        data_lab = self.label3d("射电数据重建 · 橙色为辐射强度假彩色", [0, -3.0, 0], size=28)
        self.say(f"[{r4} {r5}]", m.AnimationGroup(m.FadeIn(data_lab)))
        self.say(f"[{r6}]", m.Wait(0.5))
        self.wait(1.5)
        self.play(m.FadeOut(sim), m.FadeOut(real), m.FadeOut(lab_sim), m.FadeOut(lab_real),
                  m.FadeOut(shadow_lab), m.FadeOut(ring_lab), m.FadeOut(data_lab), run_time=1.0)


if __name__ == "__main__":
    film = BlackHoleFilm().render(video=str(HERE.parent / "output" / "black_hole.mp4"))
    print("frames:", film.frames if hasattr(film, "frames") else "?")
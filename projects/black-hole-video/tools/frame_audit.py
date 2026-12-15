"""审帧脚本：按全片时间点抽帧，统计亮度/彩色分布并输出报告。

用于无法直接 viewing 图像时的程序化检查：确认各幕有内容、不是黑屏、
文字区域有像素。时间点来自 timeline.json 的实测镜头边界。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "scenes"))

import manimgx as m  # noqa: E402
from black_hole_film import BlackHoleFilm  # noqa: E402


def frame_stats(px: bytes, w: int, h: int) -> dict:
    arr = np.frombuffer(px, dtype=np.uint8).reshape(h, w, 4)
    rgb = arr[:, :, :3].astype(float)
    lum = rgb.mean(axis=2)
    nonbg = (lum > 20).mean()
    bright = (lum > 120).mean()
    # 橙色系（吸积流）像素比例：R 高、G 中、B 低
    orange = ((rgb[:, :, 0] > 120) & (rgb[:, :, 1] > 60) & (rgb[:, :, 2] < 90)).mean()
    # 黄色系（光线）
    yellow = ((rgb[:, :, 0] > 150) & (rgb[:, :, 1] > 130) & (rgb[:, :, 2] < 110)).mean()
    # 蓝色系（网格/视界）
    blue = ((rgb[:, :, 2] > 120) & (rgb[:, :, 0] < 110)).mean()
    return {"nonbg": round(float(nonbg), 4), "bright": round(float(bright), 4),
            "orange": round(float(orange), 4), "yellow": round(float(yellow), 4),
            "blue": round(float(blue), 4)}


def main() -> int:
    tl = json.loads((ROOT / "timeline.json").read_text(encoding="utf-8"))
    # 每幕抽中间帧时刻
    times = []
    offset = 0
    for scene in tl["scenes"]:
        for shot in scene["shots"]:
            mid = offset + shot["duration_ms"] / 2 / 1000
            times.append((f"{scene['scene_id']}/{shot['shot_id']}", mid))
            offset += shot["duration_ms"]
    total_s = offset / 1000

    wanted = sorted(times, key=lambda t: t[1])
    results = []
    idx = {"i": 0}

    def sink(frame):
        if idx["i"] >= len(wanted):
            return
        name, t = wanted[idx["i"]]
        # 帧时间 = frame.index / fps；只收集接近目标时刻的帧
        ft = frame.index / 60 if hasattr(frame, "index") else None
        if ft is None or abs(ft - t) > 0.5:
            return
        stats = frame_stats(frame.pixels(), 1920, 1080)
        results.append((name, round(ft, 1), stats))
        idx["i"] += 1

    film = BlackHoleFilm().render(frames=sink)
    print(f"scene end time: {total_s:.1f}s, film frames: {idx['i']}/{len(wanted)}")
    for name, ft, s in results:
        print(f"{name:28s} t={ft:6.1f}s  {s}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
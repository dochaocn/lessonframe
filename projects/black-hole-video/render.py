"""完整渲染入口。

用法（在本目录）：
    ~/.local/share/uv/tools/manimgx/bin/python render.py          # 1080p60 正式成片
    ~/.local/share/uv/tools/manimgx/bin/python render.py preview  # 720p30 预览

输出：output/black_hole.mp4 与 output/black_hole.srt（字幕随成片自动生成）。
配音：本地 macOS say（Tingting），无需 FAL_KEY。
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "scenes"))

import manimgx as m  # noqa: E402
from black_hole_film import BlackHoleFilm  # noqa: E402

OUT = HERE / "output"


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else "final"
    OUT.mkdir(exist_ok=True)
    if mode == "preview":
        m.config.pixel_width = 1280
        m.config.pixel_height = 720
        m.config.frame_rate = 30
        video = OUT / "preview_720p.mp4"
    else:
        video = OUT / "black_hole.mp4"
    film = BlackHoleFilm().render(video=str(video))
    srt = video.with_suffix(".srt")
    if not srt.exists():
        srt.write_text(film.subtitles(), encoding="utf-8")
    print(f"video: {video}")
    print(f"subtitles: {srt}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
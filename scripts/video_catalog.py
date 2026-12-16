"""按本机实际存在的全片生成 Markdown 播放目录。"""
import json
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from urllib.parse import quote


MARKER = "<!-- 由 video_build.py catalog 自动生成。 -->"
VERSIONS = {"": "旁白", "silent": "无声", "music-only": "纯音乐", "narration-music": "旁白＋音乐"}


def movie_row(root, movie, title, version, streams):
    tracks = streams(movie)
    video = next((s for s in tracks if s["codec_type"] == "video"), None)
    if not video:
        raise ValueError("没有视频轨道")
    if not any(s["codec_type"] == "audio" for s in tracks):
        version = "无声"
    minutes, seconds = divmod(round(float(video["duration"])), 60)
    size = f"{video['width']}×{video['height']}"
    modified = movie.stat().st_mtime_ns
    date = datetime.fromtimestamp(modified / 1e9).strftime("%Y-%m-%d %H:%M")
    label = re.sub(r"([\\\[\]|*_`<>])", r"\\\1", " ".join(title.split()))
    path = movie.relative_to(root).as_posix()
    # 保留可读的中文文件名，转义空格、括号、# 等链接特殊字符。
    url = "".join(quote(c) if c.isascii() else c for c in path)
    row = f"| [{label}]({url}) | {version} | {minutes:02}:{seconds:02} | {size} | {date} |"
    return -modified, path, row


def refresh(root, streams):
    target = root / "VIDEOS.md"
    if target.exists() and not target.read_text(encoding="utf-8").startswith(MARKER):
        raise ValueError(f"{target} 缺少生成标记，已保留原文件")
    rows = []
    for folder in (root / "projects").iterdir():
        if not folder.is_dir() or folder.is_symlink():
            continue
        try:
            project = json.loads((folder / "project.json").read_text(encoding="utf-8"))
            title = project.get("title") if isinstance(project, dict) else None
        except (OSError, ValueError):
            title = None
        # 只扫描完整输出目录，排除 scenes/ 和合成中的临时目录。
        for subdir, version in VERSIONS.items():
            for movie in (folder / "output" / subdir).glob("*.mp4"):
                if movie.name.startswith(".") or not movie.is_file():
                    continue
                name = title if isinstance(title, str) and title.strip() else movie.stem
                try:
                    rows.append(movie_row(root, movie, name, version, streams))
                except (OSError, ValueError, KeyError) as exc:
                    print(f"目录跳过 {movie} · {exc}", file=sys.stderr)

    lines = [MARKER, "# 视频目录", "", "点击片名打开本机 MP4。各版本按文件更新时间从新到旧排列。", ""]
    lines.extend([f"## 正式成片 · {len(rows)} 部", ""])
    if rows:
        lines.extend(["| 片名 | 声音 | 时长 | 分辨率 | 更新时间 |", "| --- | --- | ---: | --- | --- |"])
        lines.extend(row for _, _, row in sorted(rows))
    else:
        lines.append("暂无视频。")
    lines.append("")
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        draft = Path(tmp) / target.name
        draft.write_text("\n".join(lines), encoding="utf-8")
        draft.replace(target)
    print(f"视频目录已更新 · {target}")

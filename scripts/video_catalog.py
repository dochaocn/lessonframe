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
SERIES = Path("series/hundred-thousand-whys")


def series_index(root, series=SERIES):
    """按系列配置确定栏目顺序。用工程名匹配所有声音版本，绝不从片名猜集号。"""
    base = root / series
    config = base / "categories.json"
    headings, projects = {}, {}
    if not config.exists():
        return headings, projects
    try:
        for category in json.loads(config.read_text(encoding="utf-8")):
            key = category["id"]
            if not re.fullmatch("[a-z]+", key) or key in headings:
                raise ValueError(f"栏目编号无效或重复 {key}")
            label = f"{category['name']}篇 · {category['title']}"
            headings[key] = f"[{label}]({series.as_posix()}/{key}/README.md)"
            topics = json.loads((base / key / "topics.json").read_text(encoding="utf-8"))
            slots = set()
            for topic in topics:
                # 正式 build 完成时，选题可能尚未从制作中改为已成片。
                if topic["status"] not in ("制作中", "已成片") or not topic.get("project"):
                    continue
                project = topic["project"]
                slot = topic["season"], topic["episode"]
                if (not all(type(n) is int and n > 0 for n in slot)
                        or slot in slots or project in projects):
                    raise ValueError(f"{key} 的季集号无效、重号或工程重复 · {project}")
                slots.add(slot)
                projects[project] = (key, slot)
            for project in category.get("standalone_projects", []):
                if project in projects:
                    raise ValueError(f"工程重复归类 · {project}")
                projects[project] = (key, None)
    except (KeyError, TypeError, AttributeError) as exc:
        raise ValueError(f"系列目录配置不完整 · {exc}") from exc
    return headings, projects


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
    headings, projects = series_index(root)
    groups = {}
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
                    row = movie_row(root, movie, name, version, streams)
                except (OSError, ValueError, KeyError) as exc:
                    print(f"目录跳过 {movie} · {exc}", file=sys.stderr)
                    continue
                key, slot = projects.get(folder.name, (None, None))
                groups.setdefault(key, []).append((slot, row))

    total = sum(len(rows) for rows in groups.values())
    lines = [MARKER, "# 视频目录", "", f"本机共 **{total}** 个正片版本，点击片名播放 MP4。"]
    if headings:
        lines.extend(["", f"按[系列总目录]({SERIES.as_posix()}/README.md)分栏。点击栏目名查看选题和排期，独立作品不占集号。"])
    headings[None] = "未归类"
    for key, heading in headings.items():
        rows = groups.get(key)
        if not rows:
            continue
        lines.extend(["", f"## {heading}", "",
                      "| 季集 | 片名 | 声音 | 时长 | 分辨率 | 更新时间 |",
                      "| --- | --- | --- | ---: | --- | --- |"])
        # 同一集的各版本按更新时间倒序，独立作品排在有集号的作品之后。
        for slot, row in sorted(rows, key=lambda item: (item[0] is None, *item)):
            episode = f"第 {slot[0]} 季 EP{slot[1]:02}" if slot else ("独立作品" if key else "—")
            lines.append(f"| {episode} {row[2]}")
    if not groups:
        lines.append("")
        lines.append("暂无视频。")
    lines.append("")
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        draft = Path(tmp) / target.name
        draft.write_text("\n".join(lines), encoding="utf-8")
        draft.replace(target)
    print(f"视频目录已更新 · {target}")

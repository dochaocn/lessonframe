"""按栏目校验选题，导出各栏目独立的 Markdown 目录。"""
import argparse
import json
import re
from itertools import groupby
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
LEVELS = {1: "入门", 2: "进阶", 3: "挑战"}
MARKER = "<!-- 由 catalog.py 生成，编辑同目录 topics.json 后重新导出。 -->"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate(key, rows, local):
    ids = {row["id"] for row in rows}
    if len(ids) != len(rows) or not all(re.fullmatch(key + r"-[0-9]{3,}", i) for i in ids):
        raise ValueError(f"{key} 存在重复或跨栏编号")
    seasons = {}
    for row in rows:
        uid = row["id"]
        if not set(row["related"]) <= ids - {uid}:
            raise ValueError(f"{uid} 的关联题不存在、跨栏或指向自身")
        if row["level"] not in LEVELS or not row["focus"] or not row["title"].endswith("？"):
            raise ValueError(f"{uid} 需检查难度、知识点和问题")
        status = row["status"]
        if status not in ("候选", "待制作", "制作中", "已成片"):
            raise ValueError(f"{uid} 的状态未知")
        if status == "候选":
            if "episode" in row or "season" in row:
                raise ValueError(f"{uid} 候选不能占集号")
        else:
            season, ep = row["season"], row["episode"]
            if not all(type(n) is int and n > 0 for n in (season, ep)):
                raise ValueError(f"{uid} 季号和集号必须是正整数")
            seasons.setdefault(season, []).append(ep)
        if status == "已成片":
            project = row["project"]
            if not re.fullmatch("[a-z][a-z0-9-]*", project):
                raise ValueError(f"{uid} 工程名无效")
            folder = ROOT / "projects" / project
            config = read(folder / "project.json")
            movie = ROOT / row["movie"]
            if config["project_id"] != project or config["title"] != row["title"]:
                raise ValueError(f"{uid} 与工程不符")
            if movie.parent not in (folder / "output" / s for s in ("", "music-only", "silent", "narration-music")) or movie.name != project + ".mp4":
                raise ValueError(f"{uid} 正片路径不符")
            if local and (not movie.is_file() or not movie.stat().st_size):
                raise ValueError(f"{uid} 缺少本机正片")
    for season, numbers in seasons.items():
        if sorted(numbers) != list(range(1, len(numbers) + 1)):
            raise ValueError(f"{key} 第 {season} 季有重号或缺号")


def render(category, rows):
    lines = [MARKER, f"# {category['name']}篇 · {category['title']}", "",
             "[返回总目录](../README.md) · [选题源文件](topics.json)", ""]
    scheduled = sorted((r for r in rows if "episode" in r), key=lambda r: (r["season"], r["episode"]))
    waiting = [r for r in scheduled if r["status"] != "已成片"]
    if waiting:
        r = waiting[0]
        lines.extend([f"**接下来 · 第 {r['season']} 季 EP{r['episode']:02}**　{r['title']}", ""])
    for season, items in groupby(scheduled, key=lambda r: r["season"]):
        lines.extend([f"## 第 {season} 季", ""])
        for group, batch in groupby(items, key=lambda r: r["group"]):
            lines.extend([f"### {group}", "", "| 集号 | 问题 | 关键画面 | 难度 | 进度 |", "|---|---|---|---|---|"])
            for r in batch:
                status, title = r["status"], r["title"]
                if status == "已成片":
                    title = f"[{title}](../../../{r['movie']})"
                    status = f"[已成片](../../../projects/{r['project']}/brief.md)"
                lines.append(f"| EP{r['episode']:02} | {title} | {r['visual']} | {LEVELS[r['level']]} | {status} |")
            lines.append("")
    candidates = [r for r in rows if r["status"] == "候选"]
    if candidates:
        lines.extend(["## 候选题 · 暂未排期", ""])
        for group, batch in groupby(candidates, key=lambda r: r["group"]):
            lines.extend([f"### {group}", "", "| 选题编号 | 问题 | 切入点 | 难度 |", "|---|---|---|---|"])
            for r in batch:
                lines.append(f"| {r['id']} | {r['title']} | {r['focus']} | {LEVELS[r['level']]} |")
            lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="更新各栏目目录")
    parser.add_argument("--local", action="store_true", help="同时检查本机成片存在且非空")
    args = parser.parse_args()
    drafts, titles = {}, set()
    for category in read(BASE / "categories.json"):
        key = category["id"]
        if not re.fullmatch("[a-z]+", key):
            raise ValueError(f"栏目名无效 {key}")
        folder = BASE / key
        target = folder / "README.md"
        if target in drafts:
            raise ValueError(f"栏目重复 {key}")
        rows = read(folder / "topics.json")
        validate(key, rows, args.local)
        for r in rows:
            if r["title"] in titles:
                raise ValueError(f"选题重复 {r['title']}")
            titles.add(r["title"])
        if target.exists() and not target.read_text(encoding="utf-8").startswith(MARKER):
            raise ValueError(f"保留手写文件 {target}")
        drafts[target] = render(category, rows)
    for path, content in drafts.items():
        if args.write:
            path.write_text(content, encoding="utf-8")
        elif not path.exists() or path.read_text(encoding="utf-8") != content:
            raise ValueError(f"{path} 需用 --write 更新")
    print(f"校验通过 · {len(drafts)} 个栏目 · {len(titles)} 个选题")


if __name__ == "__main__":
    main()

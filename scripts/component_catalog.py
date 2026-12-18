# /// script
# requires-python = ">=3.11"
# dependencies = ["jsonschema==4.26.0", "ffmpeg-binaries==1.1.0"]
# ///
"""检索、校验或重新渲染组件图鉴。"""

import argparse
import ast
import json
import os
import re
import tempfile
from pathlib import Path

if __package__:
    from . import component_index as index
else:
    import component_index as index

ROOT = index.ROOT
GUIDE = ROOT / "COMPONENTS.md"
START = "<!-- component-index:start -->"
END = "<!-- component-index:end -->"
SOURCE = ROOT / "scripts/component_samples.py"
IMAGES = ROOT / "docs/components"
SIZE = (576, 324)


def names():
    # ManimGX 安装在独立工具环境，读取样例键即可，无需在此导入渲染器。
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    tables = [
        node.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id == "SAMPLES"
    ]
    if len(tables) != 1 or not isinstance(tables[0], ast.Dict):
        raise ValueError("component_samples.py 应定义一个 SAMPLES 字典")
    table = tables[0]
    keys = [ast.literal_eval(key) for key in table.keys]
    if not all(isinstance(k, str) and re.fullmatch("[a-z][a-z_0-9]*", k) for k in keys) or len(keys) != len(set(keys)):
        raise ValueError("样例名重复或无效")
    return keys


def generated(config, groups, manual):
    # 手写导览已有的图只链接，新增图例自动排入补充图册。
    rows = index.flatten(groups)
    shown = set(re.findall(r"!\[.*?\]\(([^)]+)\)", manual))
    extra = {}
    for row in rows:
        pic = row["preview"]
        if pic and pic not in shown:
            extra.setdefault(pic, []).append(row["name"])
    lines = [START, "", "### 按领域查找", "", "| 分库 | 接口数 | 检索参数 |", "|---|---:|---|"]
    for key, entries in groups.items():
        info = config["domains"][key]
        lines.append(f"| [{info['name']}](components/{info['file']}) | {len(entries)} | `--domain {key}` |")
    lines.append("")
    if extra:
        lines.extend(["### 补充图例", ""])
        pictures = list(extra.items())
        for i in range(0, len(pictures), 3):
            group = pictures[i:i+3]
            labels = ["、".join(names) for _, names in group]
            lines.append("| " + " | ".join(labels) + " |")
            lines.append("|" + ":---:|" * len(group))
            lines.append("| " + " | ".join(f"![{label}]({pic})" for label, (pic, _) in zip(labels, group)) + " |")
            lines.append("")
    lines.extend(["### 公开接口", "", f"共 {len(rows)} 个接口。点名称看图例，点模块名查默认值和调用方式。", ""])
    modules = {}
    for key, records in groups.items():
        for row in records:
            modules.setdefault((key, row["id"].rsplit(".", 1)[0]), []).append(row)
    for (key, module), entries in modules.items():
        domain = config["domains"][key]["name"]
        lines.extend([f"#### {domain} · [{module}]({index.source(entries[0]['id'])})", "",
                      "| 名称 | 接口 | 用途 | 使用条件 | 参考 |", "|---|---|---|---|---|"])
        for row in entries:
            name = row["name"]
            if "art_styles" in row:
                name += f"（{index.style_label(row)}）"
            if row["preview"]:
                name = f"[{name}]({row['preview']})"
            fn = row["id"].split(".")[-1]
            use = "、".join(row["use_cases"]).replace("|", "&#124;")
            limits = "。".join(row["limitations"]).replace("|", "&#124;")
            lines.append(f"| {name} | `{fn}` | {use} | {limits} | [实例]({row['example']}) |")
        lines.append("")
    return "\n".join([*lines, END])


def check(storyboard=None, *, sync=False, redraw=()):
    config = index.manifest(check_files=True)
    groups = index.libraries(config, config["domains"])
    rows = index.flatten(groups)
    samples = names()
    index.validate(rows, {f"docs/components/{key}.png" for key in samples}, sync=sync)
    if storyboard is not None:
        index.check_assets(storyboard, rows)
    catalog = GUIDE.read_text(encoding="utf-8")
    if catalog.count(START) != 1 or catalog.count(END) != 1 or catalog.index(START) > catalog.index(END):
        raise ValueError("COMPONENTS.md 缺少唯一的索引起止标记")
    before, _, rest = catalog.partition(START)
    after = rest.partition(END)[2]
    updated = before + generated(config, groups, before + after) + after
    if not sync and updated != catalog:
        raise ValueError("COMPONENTS.md 索引过期，请运行 component_catalog.py --sync")
    used = re.findall(r"!\[.*?\]\(docs/components/(\w+)\.png\)", updated)
    if sorted(used) != sorted(samples):
        raise ValueError("请逐一登记图例，检查样例名和重复项")
    if redraw:
        render(redraw)
    for link in re.findall(r"\]\(([^)]+)\)", updated):
        path = link.split("#")[0]
        if path and "://" not in path and not (ROOT / path).exists():
            raise ValueError(f"目录链接失效 {link}")
    for name in used:
        validate(IMAGES / f"{name}.png")
    if sync:
        for key, records in groups.items():
            path = index.INDEX.parent / config["domains"][key]["file"]
            data = json.dumps(records, ensure_ascii=False, indent=2) + "\n"
            if data != path.read_text(encoding="utf-8"):
                path.write_text(data, encoding="utf-8")
        if updated != catalog:
            GUIDE.write_text(updated, encoding="utf-8")
    return len(rows), len(samples)


def validate(path):
    with path.open("rb") as source:
        header = source.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n" or header[16:24] != b"".join(
        n.to_bytes(4, "big") for n in SIZE
    ):
        raise ValueError(f"图例格式或尺寸无效 {path}")


def render(keys):
    if __package__:
        from . import video_build as build
    else:
        import video_build as build

    IMAGES.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=IMAGES) as tmp:
        for key in keys:
            env = dict(
                os.environ,
                PYTHONPATH=str(ROOT),
                PYTHONDONTWRITEBYTECODE="1",
                VIDEO_STYLE="light" if key == "strip" else "dark",
                SAMPLE_NAME=key,
            )
            clip = Path(tmp) / "sample.mp4"
            image = Path(tmp) / f"{key}.png"
            build.run(
                [
                    build.binary("manimgx"),
                    "render",
                    SOURCE,
                    "-o",
                    clip,
                    "-r",
                    "1152x648",
                    "--fps",
                    "1",
                    "--crf",
                    "1",
                ],
                env=env,
            )
            build.ff(
                "-i", clip, "-frames:v", "1", "-vf", f"scale={SIZE[0]}:{SIZE[1]}:flags=lanczos", image
            )
            validate(image)
            clip.unlink()
        for key in keys:
            (Path(tmp) / f"{key}.png").replace(IMAGES / f"{key}.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--find", nargs="+", metavar="关键词", help="按选题、名称、别名、标签或用途查找组件")
    mode.add_argument("--scope", action="store_true", help="查看默认与追加的检索范围")
    mode.add_argument("--sync", action="store_true", help="同步源码参数与图鉴索引，不渲染")
    mode.add_argument("--write", action="store_true", help="重绘图例并同步索引，默认只读检查")
    parser.add_argument("--only", action="append", help="仅重绘指定图例，可重复")
    parser.add_argument("--series", help="系列目录名")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--category", help="栏目 ID，例如 math、space")
    selection.add_argument("--project", help="按工程名或目录匹配已登记的栏目")
    parser.add_argument("--art-style", choices=index.CHOICES, help="筛选指定画风和通用组件")
    parser.add_argument("--domain", action="append", default=[], help="追加指定专业库，可重复")
    expand = parser.add_mutually_exclusive_group()
    expand.add_argument("--all", action="store_true", help="直接搜索所有领域")
    expand.add_argument("--fallback", action="store_true", help="范围内无命中时再搜索其余领域")
    parser.add_argument("--json", action="store_true", help="输出匹配组件及完整元数据")
    parser.add_argument("--limit", type=int, help="最多显示多少条匹配结果")
    args = parser.parse_args()
    if args.only and not args.write:
        parser.error("--only 需配合 --write")
    if not (args.find or args.scope) and any((args.series, args.category, args.project,
                                             args.domain, args.all, args.art_style, args.json)):
        parser.error("检索范围和 --json 需配合 --find 或 --scope")
    if not args.find and (args.limit is not None or args.fallback):
        parser.error("--limit 和 --fallback 需配合 --find")
    if args.all and args.domain:
        parser.error("--all 与 --domain 不能同时使用")
    if args.limit is not None and args.limit < 1:
        parser.error("--limit 须为正数")
    try:
        if args.find or args.scope:
            config = index.manifest()
            scope = index.scope(config, series=args.series, category=args.category, project=args.project,
                                extra=args.domain, all_domains=args.all)
            selected_style = args.art_style
            if args.project and not args.all and selected_style is None:
                selected_style = index.project_style(args.project)
            scope["art_style"] = selected_style
            if not args.json:
                context = "/".join(x for x in (scope["series"], scope["category"]) if x)
                print(f"{context or '检索范围'} · {selected_style or '全部画风'} · {', '.join(scope['domains'])}")
            if args.scope:
                if args.json:
                    print(json.dumps(scope, ensure_ascii=False))
                return
            results = index.lookup(config, scope["domains"], " ".join(args.find),
                                   fallback=args.fallback, selected_style=selected_style)[:args.limit]
            if args.json:
                print(json.dumps(results, ensure_ascii=False, indent=2))
                return
            if not results:
                print("没有匹配组件，请拆分对象、动作或同义词检索，必要时加 --domain 或 --all。")
            for row in results:
                label = "跨库命中" if row["expanded"] else "命中"
                print(f"{label} {row['domain']} · {index.style_label(row)} · {row['name']} · {row['id']} · {'，'.join(row['matches'])}")
                print(f"  {row['description']}。{'。'.join(row['limitations'])}")
                print(f"  {row['source']} · {row['preview'] or '无静态图'} · {row['example']}")
            return
        redraw = []
        if args.write:
            keys = names()
            for key in args.only or ():
                if key not in keys:
                    parser.error(f"未知图例 {key}，可选值为 {', '.join(keys)}")
            redraw = list(dict.fromkeys(args.only or keys))
        count, pictures = check(sync=args.sync or args.write, redraw=redraw)
        print(f"组件库检查通过 · {count} 个接口 · {pictures} 张图例")
    except (ValueError, OSError, SyntaxError) as exc:
        parser.exit(1, f"组件库检查失败：{exc}\n")


if __name__ == "__main__":
    main()

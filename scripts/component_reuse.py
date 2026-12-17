"""从登记、选题和分镜生成组件候选目录，不加载或执行课程源码。"""

import argparse
import ast
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKER = "<!-- 由 scripts/component_reuse.py 生成，修改 components/reuse.json 后刷新。 -->"
FIELDS = ("independence", "scope", "parameters", "cost")
PREFIX = "candidate:"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def topic_index(root):
    topics = {}
    for file in sorted((root / "series/hundred-thousand-whys").glob("*/topics.json")):
        for topic in read(file):
            key = topic["id"]
            if key in topics:
                raise ValueError(f"选题编号重复 {key}")
            topics[key] = topic
    return topics


def requests(board):
    return {
        asset[len(PREFIX) :]
        for scene in board["scenes"]
        for shot in scene["shots"]
        for asset in shot.get("assets", [])
        if asset.startswith(PREFIX)
    }


def notices(root, project, board):
    """工程 CLI 仅提醒当前申请，不改变已有协议与导出流程。"""
    keys = requests(board)
    if not keys:
        return
    entries = {item["id"]: item for item in read(root / "components/reuse.json")}
    for key in sorted(keys):
        entry = entries.get(key)
        if not entry:
            yield f"未登记候选 {key}"
        elif entry["source"].startswith("components/"):
            yield f"{key} 已入库，请改用 {public_name(entry)}"
        elif project != entry["origin"] and project not in entry.get("reviewed", {}):
            yield f"跨课复核 {key} · {entry['origin']} → {project}"


def public_name(entry):
    path, _, name = entry["source"].partition("#")
    return path[:-3].replace("/", ".") + "." + name


def grade(scores, demand):
    if type(demand) is not int or demand < 0:
        raise ValueError("选题数应为非负整数")
    if (
        not isinstance(scores, dict)
        or set(scores) != set(FIELDS)
        or any(type(n) is not int or n not in range(3) for n in scores.values())
    ):
        raise ValueError(f"评分须逐项填写 0、1 或 2，字段为 {FIELDS}")
    parts = [scores[k] for k in FIELDS] + [min(2, demand)]
    total = sum(parts)
    return parts, "应入库" if total >= 7 else "候选" if total >= 4 else "本课专用"


def locate(root, entry):
    path, _, symbol = entry["source"].partition("#")
    source = root / path
    public = path.startswith("components/")
    if (
        not (public or path.startswith(f"projects/{entry['origin']}/"))
        or not re.fullmatch(r"[a-zA-Z0-9_-]+(?:/[a-zA-Z0-9_-]+)+\.py", path)
        or not source.resolve().is_relative_to(
            (root / ("components" if public else "projects")).resolve()
        )
    ):
        raise ValueError(f"来源只能是公共组件或原工程的 Python 文件 {path}")
    tree = ast.parse(source.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name == symbol:
            return public, f"{path}#L{node.lineno}"
    raise ValueError(f"未找到顶层定义 {entry['source']}")


def evaluate(root, topics):
    entries = read(root / "components/reuse.json")
    users = defaultdict(set)
    projects = set()
    for board in sorted((root / "projects").glob("*/storyboard.json")):
        project = board.parent.name
        projects.add(project)
        for key in requests(read(board)):
            users[key].add(project)

    result = {}
    registered = set()
    for item in entries:
        key = item["id"]
        if not re.fullmatch("[a-z][a-z0-9-]*", key) or key in result:
            raise ValueError(f"编号无效或重复 {key}")
        if item["source"] in registered:
            raise ValueError(f"同一个组件不能重复登记 {item['source']}")
        registered.add(item["source"])
        origin = item["origin"]
        if origin not in projects or not all(
            isinstance(item[k], str) and item[k].strip() for k in ("name", "reason")
        ):
            raise ValueError(f"{key} 需提供来源工程、名称和理由")
        ids = item["topics"]
        if not isinstance(ids, list) or len(set(ids)) != len(ids) or not set(ids) <= topics.keys():
            raise ValueError(f"{key} 选题必须存在且不能重复 {ids}")
        future = [
            t for t in ids if topics[t]["status"] != "已成片" and topics[t].get("project") != origin
        ]
        parts, bucket = grade(item["scores"], len(future))
        public, link = locate(root, item)
        reviewed = item.get("reviewed", {})
        if (
            not isinstance(reviewed, dict)
            or not reviewed.keys() <= projects
            or any(not isinstance(v, str) or not v.strip() for v in reviewed.values())
        ):
            raise ValueError(f"{key} 复核记录需按工程名填写结论")
        pending = sorted(users[key] - {origin} - reviewed.keys())
        result[key] = dict(
            item,
            parts=parts,
            link=link,
            future=future,
            users=sorted(users[key] - {origin}),
            pending=[] if public else pending,
            stale=sorted(users[key]) if public else [],
            bucket="已入库" if public else bucket,
        )
    unknown = users.keys() - result.keys()
    if unknown:
        raise ValueError(f"分镜引用了未登记的候选 {sorted(unknown)}")
    return result


def alerts(rows):
    for key, row in rows.items():
        if row["stale"]:
            yield f"请将 {key} 的申请改为 {public_name(row)} · {', '.join(row['stale'])}"
        if row["pending"]:
            yield f"跨课复核 {key} · {row['origin']} → {', '.join(row['pending'])}"
        if row["bucket"] == "应入库":
            yield f"待提取 {key} · {sum(row['parts'])} 分"


def page(rows, topics):
    lines = [
        MARKER,
        "# 组件候选与复核记录",
        "",
        "[可视化组件目录](COMPONENTS.md) · [评分规则](docs/component-reuse.md) · [登记源文件](components/reuse.json)",
        "",
        "本页只列已评估的对象。分项依次为独立性、通用性、参数化、制作成本、未来需求。选题链接表示可能用途，跨课申请来自分镜。",
        "",
        "## 待处理",
        "",
        *([f"- {s}" for s in alerts(rows)] or ["当前没有待处理项。"]),
    ]
    for group in ("应入库", "候选", "已入库", "本课专用"):
        items = [v for v in rows.values() if v["bucket"] == group]
        if not items:
            continue
        lines.extend(["", f"## {group}（{len(items)}）"])
        for row in sorted(items, key=lambda v: (-sum(v["parts"]), v["id"])):
            points = " + ".join(map(str, row["parts"]))
            ref = public_name(row) if group == "已入库" else PREFIX + row["id"]
            lines.extend(
                [
                    "",
                    f"### {row['name']} · {sum(row['parts'])} 分",
                    "",
                    f"`{ref}` · [{row['source'].split('#')[1]}]({row['link']}) · [来源工程](projects/{row['origin']}/) · {points}",
                    "",
                    row["reason"],
                ]
            )
            for tid in row["future"]:
                topic = topics[tid]
                lines.append(
                    f"- [{tid} · {topic['title']}](series/hundred-thousand-whys/{tid.split('-')[0]}/README.md)"
                )
            for project in row["users"]:
                state = (
                    "已可直接导入"
                    if group == "已入库"
                    else row.get("reviewed", {}).get(project, "待复核")
                )
                lines.append(f"- [{project}](projects/{project}/storyboard.json) · {state}")
    return "\n".join(lines) + "\n"


def search(root, rows, topics, word, catalog_only=False):
    word = word.casefold()
    for line in (root / "COMPONENTS.md").read_text(encoding="utf-8").splitlines():
        if catalog_only and "](#" in line:
            continue  # 跳过目录导航，保留章节标题和实际用例。
        if word in line.casefold():
            print("图鉴", line)
    for key, row in rows.items():
        if word in " ".join([key, row["name"], row["source"], row["reason"], *row["topics"]]).casefold():
            print(row["bucket"], key, row["name"], sum(row["parts"]), "分", row["source"])
    for key, topic in topics.items():
        if word in " ".join([key, topic["title"], topic["focus"], topic.get("visual", "")]).casefold():
            print(topic["status"], key, topic["title"], topic["focus"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--find", metavar="关键词", help="检索公共图鉴、评分记录和各栏选题")
    parser.add_argument("--catalog-only", action="store_true", help="配合 --find 只读公共图鉴，跳过导航行")
    mode.add_argument("--write", action="store_true", help="刷新根目录 CANDIDATES.md，默认只读校验")
    args = parser.parse_args()
    try:
        if args.catalog_only:
            if not args.find:
                parser.error("--catalog-only 需要 --find 关键词")
            return search(ROOT, {}, {}, args.find, catalog_only=True)
        topics = topic_index(ROOT)
        rows = evaluate(ROOT, topics)
        if args.find:
            search(ROOT, rows, topics, args.find)
            return
        path = ROOT / "CANDIDATES.md"
        expected = page(rows, topics)
        if args.write:
            if path.is_symlink() or (
                path.exists() and not path.read_text(encoding="utf-8").startswith(MARKER)
            ):
                raise ValueError("拒绝覆盖手写目录或符号链接")
            path.write_text(expected, encoding="utf-8")
        print(
            f"选题 {len(topics)} · 登记 {len(rows)}", dict(Counter(r["bucket"] for r in rows.values()))
        )
        issues = list(alerts(rows))
        if not path.exists() or path.read_text(encoding="utf-8") != expected:
            issues.append("目录过期，请运行 uv run scripts/component_reuse.py --write")
        if issues:
            raise ValueError("\n".join(issues))
    except (OSError, ValueError, SyntaxError, KeyError, TypeError) as exc:
        parser.exit(1, f"组件复核 · {exc}\n")


if __name__ == "__main__":
    main()

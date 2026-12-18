"""读取公共接口和选材信息。检索和校验都不加载 ManimGX。"""

import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))

from styles.art import CHOICES, art_style

INDEX = ROOT / "components/catalog.json"


def parameters(node):
    if isinstance(node, ast.ClassDef):
        for item in node.body:
            if isinstance(item, ast.FunctionDef) and item.name == "__init__":
                return parameters(item)[1:]
        # Theme、Layout 等数据类由字段生成构造参数。
        return [item.target.id for item in node.body
                if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name)]
    args = node.args
    return [arg.arg for arg in [*args.posonlyargs, *args.args, args.vararg,
                                *args.kwonlyargs, args.kwarg] if arg]


def interfaces():
    result = {}
    for directory in ("components", "styles"):
        for path in sorted((ROOT / directory).rglob("*.py")):
            module = path.relative_to(ROOT).with_suffix("")
            if any(part.startswith("_") for part in module.parts):
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and not node.name.startswith("_"):
                    key = ".".join((*module.parts, node.name))
                    if key in result:
                        raise ValueError(f"重复定义 {key}")
                    result[key] = parameters(node)
    return result


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"总索引存在重复键 {key}")
        result[key] = value
    return result


def manifest(*, check_files=False):
    """检索只读总索引。全库校验时再核对磁盘分库和系列栏目。"""
    config = json.loads(INDEX.read_text(encoding="utf-8"), object_pairs_hook=_unique_keys)
    if not isinstance(config, dict) or not isinstance(config.get("series"), dict):
        raise ValueError("总索引缺少 series 配置")
    domains = config.get("domains")
    if not isinstance(domains, dict) or "common" not in domains:
        raise ValueError("总索引 domains 缺少通用库 common")
    for key, entry in domains.items():
        if (not re.fullmatch("[a-z][a-z0-9_-]*", key) or not isinstance(entry, dict)
                or not isinstance(entry.get("name"), str) or not entry["name"].strip()
                or entry.get("file") != f"catalogs/{key}.json"):
            raise ValueError(f"领域 {key} 需要名称和路径 catalogs/{key}.json")
    if check_files:
        actual = {p.stem for p in (INDEX.parent / "catalogs").glob("*.json")}
        if diff := actual ^ domains.keys():
            raise ValueError(f"分库文件与总索引不一致：{', '.join(sorted(diff))}")
    for series, rule in config["series"].items():
        if (not re.fullmatch("[a-z][a-z0-9-]*", series) or not isinstance(rule, dict)
                or not isinstance(rule.get("categories"), dict)):
            raise ValueError(f"系列配置无效 {series}")
        categories = rule["categories"]
        for key, keys in [("系列默认", rule.get("default")), *categories.items()]:
            if (not isinstance(keys, list) or not all(isinstance(d, str) and d in domains for d in keys)
                    or len(set(keys)) != len(keys)):
                raise ValueError(f"{series}/{key} 领域列表无效，检查重复或未知领域 {keys}")
        if "common" not in rule["default"]:
            raise ValueError(f"{series} 默认范围必须包含 common")
        if check_files:
            path = ROOT / "series" / series / "categories.json"
            items = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(items, list) or not all(
                    isinstance(item, dict) and isinstance(item.get("id"), str) for item in items):
                raise ValueError(f"栏目列表无效 {path}")
            ids = {item["id"] for item in items}
            if len(ids) != len(items) or ids != categories.keys():
                raise ValueError(f"{series} 栏目重复或与总索引不一致 {sorted(ids ^ categories.keys())}")
    return config


def scope(config, *, series=None, category=None, project=None, extra=(), all_domains=False):
    """明确指定范围时不静默退回全库。工程名共用视频目录的归类逻辑。"""
    rules = config["series"]
    if any(value is not None and not value.strip() for value in (series, category, project)):
        raise ValueError("系列、栏目或工程参数不能为空")
    if series and series not in rules:
        raise ValueError(f"未知系列 {series}，可选 {', '.join(rules)}")
    if project:
        if __package__:
            from . import video_catalog
        else:
            import video_catalog
        name = Path(project).name
        matches = []
        for key in [series] if series else rules:
            _, projects = video_catalog.series_index(ROOT, Path("series") / key)
            if name in projects:
                matches.append((key, projects[name][0]))
        if len(matches) != 1:
            raise ValueError(f"工程 {name} 未归类或归属不唯一，请改用 --series 和 --category 或 --domain")
        series, category = matches[0]
    if category:
        candidates = [key for key in rules if (not series or series == key)
                      and category in rules[key]["categories"]]
        if len(candidates) != 1:
            raise ValueError(f"栏目 {category} 未配置或归属不唯一，请核对 --series 和 --category")
        series = candidates[0]
    selected = list(rules[series]["default"]) if series else ["common"]
    if category:
        selected.extend(rules[series]["categories"][category])
    if unknown := set(extra) - config["domains"].keys():
        raise ValueError(f"未知领域 {', '.join(sorted(unknown))}")
    selected.extend(extra)
    if all_domains or not (series or extra):
        selected = list(config["domains"])
    return dict(series=series, category=category, domains=list(dict.fromkeys(selected)))


def libraries(config, selected):
    groups = {}
    for key in selected:
        path = INDEX.parent / config["domains"][key]["file"]
        try:
            rows = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError(f"分库 {path} 解析失败 {exc}") from exc
        if not isinstance(rows, list):
            raise ValueError(f"分库 {path} 应为数组")
        groups[key] = rows
    return groups


def flatten(groups):
    return [row for rows in groups.values() for row in rows]


def read():
    config = manifest()
    return flatten(libraries(config, config["domains"]))


def project_style(project):
    path = ROOT / "projects" / Path(project).name / "project.json"
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_keys)
    if not isinstance(data, dict):
        raise ValueError(f"工程配置应为对象 {path}")
    return art_style(data)


def style_label(row):
    if "art_styles" not in row:
        return "通用"
    return "、".join(row["art_styles"]) or "试验样片"


def lookup(config, selected, query, *, fallback=False, selected_style=None):
    """先查所选分库，只有显式请求且未命中时才读剩余文件。"""
    def find(keys, expanded):
        groups = libraries(config, keys)
        results = search(flatten(groups), query)
        if selected_style:
            results = [row for row in results if selected_style in row.get("art_styles", CHOICES)]
        owner = {row["id"]: key for key, rows in groups.items() for row in rows}
        for hit in results:
            hit.update(domain=owner[hit["id"]], expanded=expanded)
        return results

    results = find(selected, False)
    if not results and fallback:
        return find([key for key in config["domains"] if key not in selected], True)
    return results


def validate_fields(rows):
    # 选材只依赖索引，试画中尚未登记的其他源码不能阻断检索。
    seen = set()
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError(f"索引第 {i} 项应为对象")
        for field in ("id", "name", "category", "description", "example"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError(f"索引第 {i} 项缺少有效的 {field}")
        key = row["id"]
        if key in seen:
            raise ValueError(f"重复组件 ID {key}")
        seen.add(key)
        if not re.fullmatch(r"(components|styles)(?:\.[a-zA-Z]\w*){2,}", key):
            raise ValueError(f"组件 ID 无效 {key}")
        if "art_styles" in row:
            styles = row["art_styles"]
            if (not isinstance(styles, list) or any(style not in CHOICES for style in styles)
                    or len(styles) != len(set(styles))):
                raise ValueError(f"{key} 的 art_styles 需为无重复的已知画风列表")
        if "preview" not in row or (row["preview"] is not None and not isinstance(row["preview"], str)):
            raise ValueError(f"{key} 图例路径无效")
        for field in ("aliases", "tags", "use_cases", "limitations", "related"):
            values = row.get(field)
            if (not isinstance(values, list) or (not values and field not in ("aliases", "related"))
                    or not all(isinstance(v, str) and v.strip() for v in values)
                    or len(set(values)) != len(values)):
                raise ValueError(f"{key} 的 {field} 需为无重复的字符串数组")
        if "parameters" in row and (not isinstance(row["parameters"], list)
                                    or not all(isinstance(v, str) for v in row["parameters"])):
            raise ValueError(f"{key} 的 parameters 应为字符串数组")


def validate(rows, previews, *, sync=False):
    validate_fields(rows)
    api = interfaces()
    used = set()
    for row in rows:
        key = row["id"]
        if key not in api:
            raise ValueError(f"找不到公开定义 {key}")
        for other in row["related"]:
            if other == key or other not in api:
                raise ValueError(f"{key} 关联组件无效 {other}")
        example = Path(row["example"])
        if (not example.parts or example.is_absolute() or ".." in example.parts
                or example.parts[0] not in ("projects", "components", "styles", "scripts", "docs", "templates")
                or not (ROOT / example).is_file()):
            raise ValueError(f"{key} 实例路径无效 {example}")
        if row["preview"] is not None:
            if row["preview"] not in previews:
                raise ValueError(f"{key} 图例未登记 {row['preview']}")
            used.add(row["preview"])
        if sync:
            row["parameters"] = api[key]
        elif row.get("parameters") != api[key]:
            raise ValueError(f"{key} 参数已变化，请运行 component_catalog.py --sync")
    if missing := api.keys() - {row["id"] for row in rows}:
        raise ValueError(f"公开接口未入库，请补充 components/catalogs/ 对应分库：{', '.join(sorted(missing))}")
    if missing := set(previews) - used:
        raise ValueError(f"图例未关联组件：{', '.join(sorted(missing))}")


def check_assets(storyboard, rows):
    ids = {row["id"] for row in rows}
    for scene in storyboard["scenes"]:
        for shot in scene["shots"]:
            for asset in shot.get("assets", []):
                if asset.startswith(("components.", "styles.")) and asset not in ids:
                    raise ValueError(f"{scene['id']}/{shot['id']} 引用未登记组件 {asset}")


def source(key):
    return key.rsplit(".", 1)[0].replace(".", "/") + ".py"


def search(rows, query):
    """每个查询词取分数最高的命中字段，多词累加。同分时按完整 ID 排序。"""
    validate_fields(rows)
    terms = dict.fromkeys(term.casefold() for term in re.split(r"[\s,，、。？！?!]+", query) if term)
    if not terms:
        raise ValueError("请输入选题或关键词")
    results = []
    for row in rows:
        module, function = row["id"].rsplit(".", 1)
        fields = [
            (12, "接口", [row["id"], function]),
            (11, "名称", [row["name"], *row["aliases"]]),
            (6, "标签", row["tags"]),
            (5, "用途", row["use_cases"]),
            (3, "分类", [row["category"], module]),
            (2, "说明", [row["description"], *row["limitations"], *row.get("parameters", [])]),
        ]
        matches = []
        score = 0
        for term in terms:
            best = 0
            embedded = {}
            for weight, label, values in fields:
                for value in values:
                    word = value.casefold()
                    if term == word:
                        points = 3 * weight
                    elif term in word:
                        points = 2 * weight
                    elif weight >= 5 and len(word) >= 2 and word in term and not word.isascii():
                        # 从长题目提取已有词，多个对象同时命中时优先。
                        embedded.setdefault(word, (weight, f"{label} · {value}"))
                        continue
                    else:
                        continue
                    if points > best:
                        best, reason = points, f"{label} · {value}"
            if best:
                score += best
                matches.append(reason)
            elif embedded:
                for word, (weight, reason) in embedded.items():
                    if not any(word != other and word in other for other in embedded):
                        score += weight
                        matches.append(reason)
        if matches:
            results.append(dict(row, score=score, matches=list(dict.fromkeys(matches)),
                                module=module, function=function, source=source(row["id"])))
    return sorted(results, key=lambda item: (-item["score"], item["id"]))

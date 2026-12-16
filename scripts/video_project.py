# /// script
# requires-python = ">=3.11"
# dependencies = ["jsonschema==4.26.0"]
# ///
"""初始化、校验教学视频工程，并从结构化数据导出审阅稿。"""
import argparse
import json
import shutil
from pathlib import Path

from jsonschema import Draft202012Validator

if __package__:
    from . import component_reuse
else:
    import component_reuse

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates/video-project"
FILES = ("project", "storyboard", "timeline")
MARKER = "<!-- 由 video_project.py 生成。请修改 JSON 后重新导出。 -->"


def read_json(path):
    def unique_keys(pairs):
        data = {}
        for key, value in pairs:
            if key in data:
                raise ValueError(f"{path}: 重复字段 {key}")
            data[key] = value
        return data

    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: {exc}") from exc


def check_schema(name, data):
    schema = read_json(ROOT / "schemas" / f"{name}.schema.json")
    Draft202012Validator.check_schema(schema)
    for error in Draft202012Validator(schema).iter_errors(data):
        raise ValueError(f"{name}.json {error.json_path}: {error.message}")


def match_ids(where, items, events, key):
    ids = [item["id"] for item in items]
    if len(ids) != len(set(ids)):
        raise ValueError(f"{where}: 分镜 ID 重复 {ids}")
    refs = [event[key] for event in events]
    if refs != ids:
        raise ValueError(f"{where}: 时间轴 {key} 应依次为 {ids}，实际为 {refs}")


def check_shot(folder, where, shot, timing, measured):
    match_ids(where + "/actions", shot["actions"], timing["actions"], "action_id")
    match_ids(where + "/narration", shot["narration"], timing["speech"], "narration_id")
    for track in ("actions", "speech", "captions"):
        previous = 0
        for index, event in enumerate(timing[track]):
            start = event["start_ms"]
            end = start + event["duration_ms"]
            label = f"{where}/{track}[{index}]"
            if end > timing["duration_ms"]:
                raise ValueError(f"{label}: 结束时间 {end} ms 超出镜头")
            if start < previous:
                raise ValueError(f"{label}: 事件顺序错误或同轨重叠")
            previous = start if track == "actions" else end

    voices = {event["narration_id"]: event for event in timing["speech"]}
    for ref, voice in voices.items():
        path = voice.get("audio_path")
        if measured and not path:
            raise ValueError(f"{where}/{ref}: 实测时间轴缺少 audio_path")
        if path:
            audio = (folder / path).resolve()
            if ".." in Path(path).parts or not audio.is_relative_to(folder.resolve() / "audio"):
                raise ValueError(f"{where}/{ref}: 音频路径超出 audio/ 目录")
            if measured and not audio.is_file():
                raise ValueError(f"{where}/{ref}: 找不到配音文件 {path}")

    for caption in timing["captions"]:
        ref = caption.get("narration_id")
        if ref is None:
            continue
        if ref not in voices:
            raise ValueError(f"{where}: 字幕引用未知旁白 {ref}")
        voice = voices[ref]
        if (caption["start_ms"] >= voice["start_ms"] + voice["duration_ms"]
                or voice["start_ms"] >= caption["start_ms"] + caption["duration_ms"]):
            raise ValueError(f"{where}: 字幕与对应旁白 {ref} 在时间上没有交集")


def validate(folder):
    docs = [read_json(folder / f"{name}.json") for name in FILES]
    return validate_documents(folder, *docs)


def validate_documents(folder, project, board, timeline):
    """同一套约束用于源文件和制作时生成的实测时间轴。"""
    for name, data in zip(FILES, (project, board, timeline)):
        check_schema(name, data)
        if data["project_id"] != project["project_id"]:
            raise ValueError(f"{name}.json: project_id 与 project.json 不一致")

    measured = timeline["timing"] == "measured"
    match_ids("scenes", board["scenes"], timeline["scenes"], "scene_id")
    total = 0
    for scene, track in zip(board["scenes"], timeline["scenes"]):
        sid = scene["id"]
        match_ids(sid, scene["shots"], track["shots"], "shot_id")
        duration = 0
        for shot, timing in zip(scene["shots"], track["shots"]):
            check_shot(folder, f"{sid}/{shot['id']}", shot, timing, measured)
            duration += timing["duration_ms"]
        if not measured and duration != scene["estimated_duration_ms"]:
            raise ValueError(f"{sid}: 镜头合计 {duration} ms 与分镜预算不一致")
        total += duration
    video = project["video"]
    if abs(total - video["target_duration_ms"]) > video["tolerance_ms"]:
        raise ValueError(f"全片 {total} ms 超出目标 {video['target_duration_ms']} ± {video['tolerance_ms']} ms")
    return project, board, timeline, total


def export(folder, project, board, timeline, total):
    title = project["title"]
    plan = [MARKER, f"# {title} · 分镜", f"时间基准 `{timeline['timing']}`，全片 {total} ms。"]
    script = [MARKER, f"# {title} · 解说词"]
    offset = 0
    for scene, track in zip(board["scenes"], timeline["scenes"]):
        heading = f"## {scene['id']} · {scene['title']}"
        plan.extend([heading, scene["objective"]])
        script.append(heading)
        for shot, timing in zip(scene["shots"], track["shots"]):
            end = offset + timing["duration_ms"]
            plan.append(f"### {shot['id']} · {offset}–{end} ms")
            plan.append(shot["visual"])
            for action in shot["actions"]:
                plan.append(f"- {action['text']}")
            script.append(f"### {shot['id']}")
            if not shot["narration"]:
                script.append(f"（无旁白，{end - offset} ms）")
            for line in shot["narration"]:
                script.append(f"**{line['id']}**　{line['text']}")
                plan.append(f"> {line['text']}")
            offset = end
    outputs = {folder / "storyboard.md": plan, folder / "narration.md": script}
    for path in outputs:
        if path.is_symlink() or (path.exists() and not path.read_text(encoding="utf-8").startswith(MARKER)):
            raise ValueError(f"拒绝覆盖非生成文件 {path}")
    for path, lines in outputs.items():
        path.write_text("\n\n".join(lines) + "\n", encoding="utf-8")


def init_project(project_id):
    # 在创建目录前检查 ID，阻止路径穿越或覆盖已有工程。
    docs = validate(TEMPLATE)[:3]
    for name, data in zip(FILES, docs):
        data["project_id"] = project_id
        check_schema(name, data)
    folder = ROOT / "projects" / project_id
    shutil.copytree(TEMPLATE, folder)
    for directory in ("assets", "audio", "scenes", "previews", "output"):
        (folder / directory).mkdir(exist_ok=True)
    for name, data in zip(FILES, docs):
        text = json.dumps(data, ensure_ascii=False, indent=2)
        (folder / f"{name}.json").write_text(text + "\n", encoding="utf-8")
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="复制可替换的数学示例到 projects/").add_argument("project_id")
    for name, help_text in [("check", "检查协议和跨文件约束"), ("export", "校验并导出分镜与旁白 Markdown")]:
        commands.add_parser(name, help=help_text).add_argument("folder", type=Path)
    args = parser.parse_args()
    try:
        folder = init_project(args.project_id) if args.command == "init" else args.folder
        project, board, timeline, total = validate(folder)
        for note in component_reuse.notices(ROOT, folder.name, board):
            print(f"组件提示 · {note} · 见 CANDIDATES.md")
        if args.command != "check":
            export(folder, project, board, timeline, total)
        print(f"校验通过 · {folder} · {len(board['scenes'])} 幕 · {total} ms · {timeline['timing']}")
        if args.command == "init":
            print("已复制示例内容。请替换课程信息、分镜、时间轴和教学说明。")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"工程错误：{exc}\n")


if __name__ == "__main__":
    main()

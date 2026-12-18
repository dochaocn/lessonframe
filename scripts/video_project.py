# /// script
# requires-python = ">=3.11"
# dependencies = ["jsonschema==4.26.0"]
# ///
"""初始化、校验教学视频工程，并从结构化数据导出审阅稿。"""
import argparse
import json
import shutil
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]

if __package__:
    from . import video_timing
else:
    import video_timing
    sys.path.insert(0, str(ROOT))

from styles.art import CHOICES, LOCAL, art_style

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
    for scene, track in zip(board["scenes"], timeline["scenes"]):
        sid = scene["id"]
        match_ids(sid, scene["shots"], track["shots"], "shot_id")
        duration = 0
        for shot, timing in zip(scene["shots"], track["shots"]):
            check_shot(folder, f"{sid}/{shot['id']}", shot, timing, measured)
            duration += timing["duration_ms"]
        if not measured and duration != scene["estimated_duration_ms"]:
            raise ValueError(f"{sid}: 镜头合计 {duration} ms 与分镜预算不一致")
    video = project["video"]
    times = video_timing.durations(timeline)
    basis = video.get("duration_basis", "content")
    if abs(times[basis + "_ms"] - video["target_duration_ms"]) > video["tolerance_ms"]:
        raise ValueError(f"{video_timing.duration_summary(times)}。{budget(video)}，超出目标")
    # 保留第四个返回值的正文语义，避免旧版 plan.json 的输入摘要失效。
    return project, board, timeline, times["content_ms"]


def budget(video):
    playback = video.get("duration_basis") == "playback"
    return f"{'播放' if playback else '正文'}目标 {video['target_duration_ms']} ± {video['tolerance_ms']} ms"


def print_summary(data):
    print(json.dumps(data, ensure_ascii=False, separators=(",", ":")))


def selected_event(parts, shot, track, offset):
    matches = []
    for kind, items, events in (("action", shot["actions"], track["actions"]),
                                ("narration", shot["narration"], track["speech"])):
        if len(parts) == 4 and parts[2] != kind:
            continue
        for item, event in zip(items, events):
            if item["id"] != parts[-1]:
                continue
            match = dict(item, kind=kind, scene_id=parts[0], shot_id=parts[1], timeline=event,
                         shot_playback_ms=offset, playback_ms=offset + event["start_ms"])
            if kind == "narration":
                match["captions"] = [c for c in track["captions"] if c.get("narration_id") == item["id"]]
            matches.append(match)
    if len(matches) > 1:
        raise ValueError(f"{'/'.join(parts)} 同时匹配动作和旁白，请指定 action 或 narration")
    if not matches:
        raise ValueError(f"未找到 ID {'/'.join(parts)}")
    return matches[0]


def project_summary(project, board, timeline, selector=None):
    """全片统计始终基于已校验的源稿。只展开指定范围的分镜和时间。"""
    video = project["video"]
    positions = {(sid, t["shot_id"]): (ms, t) for ms, sid, t in video_timing.shots(timeline)}
    counts = {
        "scenes": len(board["scenes"]), "shots": len(positions),
        "actions": sum(len(t["actions"]) for _, t in positions.values()),
        "narration": sum(len(t["speech"]) for _, t in positions.values()),
        "captions": sum(len(t["captions"]) for _, t in positions.values()),
    }
    result = dict(project_id=project["project_id"], art_style=art_style(project), timing=timeline["timing"], counts=counts,
                  **video_timing.durations(timeline), duration_basis=video.get("duration_basis", "content"),
                  target_duration_ms=video["target_duration_ms"], tolerance_ms=video["tolerance_ms"])
    if selector is None:
        return result
    parts = selector.split("/")
    if len(parts) > 4 or not all(parts) or (len(parts) == 4 and parts[2] not in ("action", "narration")):
        raise ValueError("请用 幕/镜头/action/动作 或 幕/镜头/narration/旁白 定位")
    for scene in board["scenes"]:
        if parts[0] != scene["id"]:
            continue
        shots = []
        for shot in scene["shots"]:
            if len(parts) > 1 and parts[1] != shot["id"]:
                continue
            offset, track = positions[scene["id"], shot["id"]]
            if len(parts) > 2:
                return dict(result, event=selected_event(parts, shot, track, offset))
            shots.append(dict(shot, playback_ms=offset, timeline=track))
        if shots:
            renderer = scene.get("renderer", project["renderer"])
            return dict(result, scene=dict(scene, shots=shots, renderer=renderer))
    raise ValueError(f"未找到 ID {selector}")


def export(folder, project, board, timeline, total):
    title = project["title"]
    summary = video_timing.duration_summary(video_timing.durations(timeline))
    header = f"时间基准 `{timeline['timing']}`，{summary}。{budget(project['video'])}。"
    plan = [MARKER, f"# {title} · 分镜", header]
    script = [MARKER, f"# {title} · 解说词", header]
    offset = 0
    for index, (scene, track) in enumerate(zip(board["scenes"], timeline["scenes"])):
        heading = f"## {scene['id']} · {scene['title']}"
        plan.extend([heading, scene["objective"]])
        script.append(heading)
        for shot, timing in zip(scene["shots"], track["shots"]):
            end = offset + timing["duration_ms"]
            gap = index * video_timing.SCENE_GAP_MS
            label = (f"### {shot['id']} · {offset}–{end} ms（正文）"
                     f" · {offset + gap}–{end + gap} ms（播放）")
            plan.append(label)
            plan.append(shot["visual"])
            for action in shot["actions"]:
                plan.append(f"- {action['text']}")
            script.append(label)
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


def init_project(project_id, selected_style=LOCAL):
    # 在创建目录前检查 ID，阻止路径穿越或覆盖已有工程。
    docs = validate(TEMPLATE)[:3]
    docs[0]["art_style"] = selected_style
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
    init = commands.add_parser("init", help="复制可替换的数学示例到 projects/")
    init.add_argument("project_id")
    init.add_argument("--art-style", choices=CHOICES, default=LOCAL, help=f"画风，默认{LOCAL}")
    check = commands.add_parser("check", help="检查协议和跨文件约束")
    check.add_argument("folder", type=Path)
    check.add_argument("--summary", action="store_true", help="输出全片统计 JSON")
    check.add_argument("--id", metavar="幕[/镜头[/事件]]", help="在摘要中展开指定 ID 的源稿和时间")
    commands.add_parser("export", help="校验并导出分镜与旁白 Markdown").add_argument("folder", type=Path)
    args = parser.parse_args()
    try:
        folder = init_project(args.project_id, args.art_style) if args.command == "init" else args.folder
        project, board, timeline, total = validate(folder)
        if args.command == "check" and (args.summary or args.id is not None):
            return print_summary(project_summary(project, board, timeline, args.id))
        if args.command != "check":
            export(folder, project, board, timeline, total)
        summary = video_timing.duration_summary(video_timing.durations(timeline))
        print(f"校验通过 · {folder} · {len(board['scenes'])} 幕 · {summary} · {budget(project['video'])} · {timeline['timing']}")
        if args.command == "init":
            print("已复制示例内容。请替换课程信息、分镜、时间轴和教学说明。")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"工程错误：{exc}\n")


if __name__ == "__main__":
    main()

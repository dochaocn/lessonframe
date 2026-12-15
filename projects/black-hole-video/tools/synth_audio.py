"""合成解说词配音并测量时长，生成实测 timeline.json。

用法（工程根目录下）：
    python3 tools/synth_audio.py

依赖：macOS 的 say 与 afconvert。逐句合成到 audio/<scene>/<nid>.wav，
测得时长后按镜头顺序排布 speech 与 captions，写回 timeline.json（timing=measured）。
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scenes"))
import narration as N  # noqa: E402

AUDIO = ROOT / "audio"
PROJECT = ROOT / "project.json"
STORY = ROOT / "storyboard.json"
TIMELINE = ROOT / "timeline.json"

LEAD_IN_MS = 300  # 每镜头开头留白


def synth(text: str, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    aiff = out.with_suffix(".aiff")
    subprocess.run(
        ["say", "-v", N.VOICE, "-r", str(N.RATE), "-o", str(aiff), text],
        check=True,
    )
    subprocess.run(
        ["afconvert", "-f", "WAVE", "-d", "LEI16@22050", str(aiff), str(out)],
        check=True,
    )
    aiff.unlink(missing_ok=True)


def duration_ms(path: Path) -> int:
    info = subprocess.run(["afinfo", str(path)], capture_output=True, text=True, check=True)
    m = re.search(r"estimated duration:\s*([\d.]+)\s*sec", info.stdout)
    return round(float(m.group(1)) * 1000)


def main() -> int:
    storyboard = json.loads(STORY.read_text(encoding="utf-8"))
    scene_budget = {s["id"]: s["estimated_duration_ms"] for s in storyboard["scenes"]}

    # 逐句合成并测时
    measured: dict[tuple[str, str], int] = {}
    for scene_id, shot_id, nid, text in N.LINES:
        out = AUDIO / scene_id / f"{nid}.wav"
        print(f"synth {scene_id}/{nid}: {text}")
        synth(text, out)
        measured[(scene_id, nid)] = duration_ms(out)

    # 按 storyboard 场景/镜头顺序构建实测时间轴
    scenes_json = []
    total = 0
    for scene in storyboard["scenes"]:
        sid = scene["id"]
        tail = N.SCENE_TAIL_MS.get(sid, 800)
        shots_json = []
        for shot in scene["shots"]:
            shot_id = shot["id"]
            narr = shot["narration"]
            acts = shot["actions"]
            # 先排旁白，得到每句起止，供动作对齐
            speech, captions = [], []
            t = LEAD_IN_MS
            spans = []  # (start, end) per narration line
            for line in narr:
                nid = line["id"]
                dur = measured[(sid, nid)]
                rel = f"audio/{sid}/{nid}.wav"
                speech.append({"narration_id": nid, "start_ms": t, "duration_ms": dur, "audio_path": rel})
                captions.append({"narration_id": nid, "start_ms": t, "duration_ms": dur, "text": line["text"]})
                spans.append((t, t + dur))
                t += dur + N.GAP_MS
            # 动作轨与分镜动作一一对应：均分旁白区间，顺序不重叠
            actions_json = []
            narr_end = spans[-1][1] if spans else 0
            if acts and spans:
                n = len(acts)
                span_total = narr_end - LEAD_IN_MS
                dur_each = span_total // n
                for i, act in enumerate(acts):
                    start = LEAD_IN_MS + i * dur_each
                    end = narr_end if i == n - 1 else LEAD_IN_MS + (i + 1) * dur_each
                    actions_json.append({"action_id": act["id"], "start_ms": start, "duration_ms": end - start})
            # 镜头时长：旁白结束 + 尾部停顿
            duration = max(narr_end, 0) + tail if narr else tail + 1000
            shots_json.append({
                "shot_id": shot_id,
                "duration_ms": duration,
                "actions": actions_json,
                "speech": speech,
                "captions": captions,
            })
            total += duration
        scenes_json.append({"scene_id": sid, "shots": shots_json})
        print(f"scene {sid}: {sum(s['duration_ms'] for s in shots_json)} ms (预算 {scene_budget[sid]})")

    timeline = {
        "$schema": "../../schemas/timeline.schema.json",
        "version": "0.1.0",
        "project_id": "black-hole-video",
        "timing": "measured",
        "scenes": scenes_json,
    }
    TIMELINE.write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"全片实测总时长：{total} ms = {total/1000:.1f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
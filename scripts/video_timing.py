"""按实测语音长度调整镜头内时间，并以同一时间基准导出全片字幕。"""
from copy import deepcopy

HOLD_MS = 1000
FADE_MS = 300
SCENE_GAP_MS = HOLD_MS + FADE_MS


def playback_ms(timeline):
    """分幕素材保持原长，成片只在相邻两幕间插入停留和淡化。"""
    scenes = timeline["scenes"]
    content = sum(shot["duration_ms"] for scene in scenes for shot in scene["shots"])
    return content + (len(scenes) - 1) * SCENE_GAP_MS


def shots(timeline, gap_ms=SCENE_GAP_MS):
    """逐镜头给出含幕间转场的成片偏移（毫秒）。"""
    offset = 0
    for scene in timeline["scenes"]:
        for shot in scene["shots"]:
            yield offset, scene["scene_id"], shot
            offset += shot["duration_ms"]
        offset += gap_ms


def retime(plan, recordings):
    """录音按 (幕, 镜头, 语句) 寻址，返回独立副本。保留原镜头和思考时间下限。"""
    result = deepcopy(plan)
    result["timing"] = "measured"
    for _, sid, shot in shots(result):
        regions = {}
        cursor = 0
        for line in shot["speech"]:
            ref = line["narration_id"]
            path, length = recordings[sid, shot["shot_id"], ref]
            start = line["start_ms"]
            actual = max(cursor, start)
            regions[ref] = (start, line["duration_ms"], actual, length)
            line.update(start_ms=actual, duration_ms=length, audio_path=path)
            cursor = actual + length

        # 旁白字幕相对该句缩放。无旁白提示与镜头动作使用独立的设计时间。
        for caption in shot["captions"]:
            if "narration_id" not in caption:
                continue
            start, old, actual, length = regions[caption["narration_id"]]
            a = caption["start_ms"] - start
            b = a + caption["duration_ms"]
            left = actual + round(a * length / old)
            right = actual + round(b * length / old)
            caption.update(start_ms=left, duration_ms=right - left)
        shot["duration_ms"] = max(shot["duration_ms"], cursor)
    return result


def srt_time(ms):
    seconds, millis = divmod(ms, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{millis:03}"


def srt(timeline, gap_ms=SCENE_GAP_MS):
    blocks = []
    for offset, _, shot in shots(timeline, gap_ms):
        for caption in shot["captions"]:
            start = offset + caption["start_ms"]
            end = start + caption["duration_ms"]
            text = "\n".join(line.strip() for line in caption["text"].splitlines() if line.strip())
            blocks.append(f"{len(blocks)+1}\n{srt_time(start)} --> {srt_time(end)}\n{text}\n")
    return "\n".join(blocks)

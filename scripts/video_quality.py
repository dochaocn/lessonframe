"""把渲染时记录的对象、字幕和制作时间轴对应到指定版本的成片。"""

from itertools import zip_longest

if __package__:
    from . import video_timing as timing
else:
    import video_timing as timing

from styles.classroom import layout_for


def summary(report, path):
    """只统计 checks。独立字幕比对和全片人工提示不重复折算成检查点。"""
    counts = {"pass": 0, "fail": 0, "manual": 0}
    pending = {"fail": [], "manual": []}
    for check in report["checks"]:
        status = check["status"]
        counts[status] += 1
        if status == "pass":
            continue
        item = {k: check[k] for k in ("scene_id", "shot_id", "playback_ms", "frame", "evidence", "kind")}
        if status == "fail":
            item["label"] = check["label"]
        pending[status].append(item)
    return {
        "report": str(path), "counts": counts, "srt_matches": report["srt_matches"],
        "playback_ms": report["playback_ms"], "pending": pending, "manual_review": report["manual_review"],
    }


def observation(probe, scene, shot, layout):
    kind = probe["kind"]
    if kind == "text_bounds":
        top, bottom = getattr(layout, probe["zone"])
        expected = [layout.margin, top, 1 - layout.margin, bottom]
        actual = probe["bounds"]
        left, y, right, base = actual
        ok = expected[0] <= left < right <= expected[2] and top <= y < base <= bottom
        label = probe["label"]
    elif kind == "reading":
        label = probe["parameter"]
        value = scene.get("parameters", {}).get(label)
        if type(value) not in (int, float):
            raise ValueError(f"{scene['id']}/{shot['shot_id']} 缺少数值参数 {label}")
        fmt = f".{probe['decimals']}f"
        expected, actual = format(value, fmt), format(probe["value"], fmt)
        ok = actual == expected
    elif kind == "caption_sync":
        label = "关键时刻字幕"
        expected = probe["expected"]
        actual = next(
            (
                c["text"]
                for c in shot["captions"]
                if c["start_ms"] <= probe["at_ms"] < c["start_ms"] + c["duration_ms"]
            ),
            None,
        )
        ok = expected == actual
    else:
        raise ValueError(f"未知检查类型 {kind}")
    return {
        "kind": kind,
        "label": label,
        "expected": expected,
        "actual": actual,
        "status": "pass" if ok else "fail",
    }


def inspect_movie(board, timeline, gap, size, probes, subtitles):
    width, height, fps = size
    layout = layout_for(width, height)
    times = timing.durations(timeline, gap)
    scenes = {scene["id"]: scene for scene in board["scenes"]}
    shots = {(sid, shot["shot_id"]): (offset, shot) for offset, sid, shot in timing.shots(timeline, gap)}
    checks = []

    def add(key, at, **item):
        offset, shot = shots[key]
        if not 0 <= at < shot["duration_ms"]:
            raise ValueError(f"{key} 检查点 {at} ms 超出镜头")
        ms = offset + at
        # 镜头末尾不能舍入到下一镜头或转场的首帧。
        end_frame = timing.frame_at(offset + shot["duration_ms"], fps)
        if end_frame <= timing.frame_at(offset, fps):
            raise ValueError(f"{key} 镜头不足一帧，无法提取独立证据")
        frame = min(end_frame - 1, timing.frame_at(ms, fps))
        checks.append(
            dict(
                scene_id=key[0],
                shot_id=key[1],
                playback_ms=ms,
                frame=frame,
                evidence=f"quality/frame-{frame:06d}.png",
                **item,
            )
        )

    for sid, items in probes.items():
        for probe in items:
            key = sid, probe["shot_id"]
            if key not in shots:
                raise ValueError(f"检查点引用未知镜头 {key}")
            add(key, probe["at_ms"], **observation(probe, scenes[sid], shots[key][1], layout))

    # 对照交付目录的独立 SRT，不能用共享制作目录中另一声音版本的字幕。
    expected = timing.srt(timeline, gap).strip()
    actual = subtitles.strip() if subtitles is not None else None
    captions = [
        (key, c["start_ms"], c["duration_ms"]) for key, (_, shot) in shots.items() for c in shot["captions"]
    ]
    if actual is None and not expected:
        add(
            next(iter(shots)),
            0,
            kind="srt",
            label="缺少 subtitles.srt",
            expected="",
            actual=None,
            status="fail",
        )
    elif actual != expected:
        pairs = zip_longest(
            expected.split("\n\n") if expected else [], actual.split("\n\n") if actual else []
        )
        for i, (want, found) in enumerate(pairs):
            if want == found:
                continue
            if i < len(captions):
                key, start, duration = captions[i]
            else:
                key = next(reversed(shots))
                start, duration = shots[key][1]["duration_ms"] - 1, 1
            add(
                key,
                start + duration // 2,
                kind="srt",
                label=f"SRT #{i + 1}",
                expected=want,
                actual=found,
                status="fail",
            )

    covered = {(item["scene_id"], item["shot_id"]) for item in checks if item["kind"] != "srt"}
    for key, (_, shot) in shots.items():
        if key not in covered:
            add(
                key,
                shot["duration_ms"] // 2,
                kind="manual",
                label="镜头未设检查点，请看实帧",
                status="manual",
            )
    checks.sort(key=lambda item: item["playback_ms"])
    errors = sum(c["status"] == "fail" for c in checks)
    return dict(
        **times,
        fps=fps,
        errors=errors,
        checks=checks,
        srt_matches=actual == expected,
        manual_review=[
            "未设检查点的文字与读数、单位和知识依据",
            "运动路径、遮挡、水印与字形",
            "烧录字幕、实际听感与关键词同步、答题停顿",
        ],
    )

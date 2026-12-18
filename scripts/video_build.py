# /// script
# requires-python = ">=3.11"
# dependencies = ["jsonschema==4.26.0", "ffmpeg-binaries==1.1.0", "edge-tts==7.4.2"]
# ///
"""本地制作教学视频。默认从项目读取，写入 output/，预览单独写入 previews/。"""
import argparse
import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import wave
from fractions import Fraction
from pathlib import Path

import edge_tts
from aiohttp import ClientError

if __package__:
    from . import video_catalog, video_quality
    from . import video_project as vp
    from . import video_timing as timing
else:
    import video_catalog
    import video_project as vp
    import video_timing as timing
    if str(vp.ROOT) not in sys.path:
        sys.path.insert(0, str(vp.ROOT))
    import video_quality

from scripts import component_catalog
from scripts import video_renderer as renderer
from scripts.video_tools import binary, digest, run
from styles.art import LOCAL, art_style
from styles.classroom import layout_for, theme_for

RATE = 48000
DEFAULT_VOICE = "zh-CN-YunjianNeural"
VOICE_GAIN_DB = 1
DEFAULT_MUSIC = vp.ROOT / "music" / "periodic.mp3"
DEFAULT_MUSIC_VOLUME = 0.40
MUSIC_FORMATS = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus", ".aiff"}


def ff(*args):
    return run([binary("ffmpeg"), "-nostdin", "-v", "error", "-xerror", "-y", *args])


def streams(path):
    return json.loads(run([binary("ffprobe"), "-v", "error", "-show_streams",
                           "-of", "json", path]))["streams"]


def default_music(override=None):
    path = override.resolve() if override is not None else DEFAULT_MUSIC
    if not path.is_file():
        raise ValueError(f"找不到配乐 {path}，请用 --music-file 指定文件或用 --no-music 关闭配乐")
    if path.suffix.lower() not in MUSIC_FORMATS:
        raise ValueError(f"不支持的配乐格式：{path}")
    if not any(s["codec_type"] == "audio" for s in streams(path)):
        raise ValueError(f"背景音乐没有音轨：{path}")
    return path


def doctor(voice, check_voice):
    problems = []
    try:
        print(f"{renderer.NAME} · {renderer.doctor()}")
    except (ValueError, OSError) as exc:
        problems.append(str(exc))
    for name in ("ffmpeg", "ffprobe"):
        try:
            exe = binary(name)
            version = run([exe, "-version"]).decode().splitlines()[0]
            print(f"{name} · {version} · {exe}")
        except (ValueError, OSError) as exc:
            problems.append(str(exc))
    if problems:
        raise ValueError("\n".join(problems))
    encoders = ff("-encoders").decode()
    for codec in ("libx264", "aac"):
        if codec not in encoders:
            raise ValueError(f"FFmpeg 缺少编码器 {codec}")
    if " subtitles " not in ff("-filters").decode():
        raise ValueError("FFmpeg 缺少字幕滤镜 subtitles")
    status = "未联网试读"
    if check_voice:
        with tempfile.TemporaryDirectory() as tmp:
            sample = Path(tmp) / "test.wav"
            EdgeSpeech(voice, "+0%").write("语音测试。", sample)
            if not any(pcm(sample)):
                raise ValueError("Edge TTS 试读返回空录音")
        status = "联网试读通过"
    print(f"edge-tts · {edge_tts.__version__} · {voice} · {status}")


def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def file_digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


class EdgeSpeech:
    def __init__(self, voice, rate):
        if not isinstance(rate, str) or not re.fullmatch(r"[+-][0-9]+%", rate):
            raise ValueError("Edge TTS 语速需使用带正负号的百分比，如 +10% 或 -5%")
        self.voice = voice
        self.rate = rate
        self.key = ["edge-tts", edge_tts.__version__, voice, rate, "trim-zero-ends"]

    def write(self, text, path):
        mp3 = path.with_suffix(".mp3")
        try:
            edge_tts.Communicate(text, self.voice, rate=self.rate).save_sync(str(mp3))
        except (ClientError, TimeoutError, edge_tts.exceptions.EdgeTTSException) as exc:
            raise ValueError(f"Edge TTS 合成失败（{self.voice}，{type(exc).__name__}），"
                             "请检查网络和音色后重试") from exc
        # 逐句合成会附带首尾静音。只从两端移除零采样，保留句中停顿和轻声。
        trim = "silenceremove=start_periods=1:start_threshold=0"
        ff("-i", mp3, "-af", f"aformat=sample_fmts=s16,{trim},areverse,{trim},areverse",
           "-ac", "1", "-ar", str(RATE), "-c:a", "pcm_s16le", path)


class PiperSpeech:
    """一次制作只载入一次模型，缓存区分模型、配置和朗读速度。"""
    def __init__(self, model, length_scale):
        from importlib.metadata import version
        try:
            from piper_tts import PiperVoice, SynthesisConfig
        except ImportError as exc:
            raise ValueError("使用 --model 时请运行 uv run --with piper-tts==1.9.1 scripts/video_build.py …") from exc
        config = Path(str(model) + ".json")
        checksum = file_digest(model)
        self.key = ["piper", version("piper-tts"), checksum, digest(vp.read_json(config)), length_scale]
        self.voice = PiperVoice.load(model, config_path=config)
        self.options = SynthesisConfig(length_scale=length_scale)

    def write(self, text, path):
        with wave.open(str(path), "wb") as out:
            self.voice.synthesize_wav(text, out, syn_config=self.options)


def speech_file(folder, key, text, engine, stats=None):
    sid, shot, ref = key
    cache = folder / "audio" / "generated" / sid / shot
    identity = [text, engine.key]
    path = cache / f"{ref}-{digest(identity)[:16]}.wav"
    if not path.resolve().is_relative_to(folder / "audio"):
        raise ValueError("语音缓存路径超出工程 audio/ 目录")
    cached = path.exists()
    if not cached:
        cache.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            new = Path(tmp) / "speech.wav"
            try:
                engine.write(text, new)
            except (ValueError, OSError) as exc:
                raise ValueError(f"{'/'.join(key)} 配音失败：{exc}") from exc
            if not new.exists() or not any(pcm(new)):
                raise ValueError(f"没有生成配音 {key}")
            new.replace(path)
    if stats is not None:
        stats["cached" if cached else "generated"] += 1
    return path


def pcm(path):
    if path.suffix.lower() == ".wav":
        try:
            with wave.open(str(path), "rb") as audio:
                if (audio.getnchannels(), audio.getsampwidth(), audio.getframerate()) == (1, 2, RATE):
                    return audio.readframes(audio.getnframes())
        except wave.Error:
            pass  # 让 FFmpeg 处理 Python wave 不支持的 WAV 编码
    return ff("-i", path, "-map", "0:a:0", "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-")


def write_audio(folder, destination, timeline, total):
    # 每毫秒恰好 48 个采样，按全片偏移插入静音，不累计逐段取整误差。
    with wave.open(str(destination), "wb") as out:
        out.setparams((1, 2, RATE, 0, "NONE", ""))
        for offset, _, shot in timing.shots(timeline):
            for event in shot["speech"]:
                frame = (offset + event["start_ms"]) * (RATE // 1000)
                data = pcm(folder / event["audio_path"])
                if frame < out.tell() or len(data) > event["duration_ms"] * (RATE // 1000) * 2:
                    raise ValueError(f"录音时长或位置已改变，请重新测时：{event['audio_path']}")
                out.writeframesraw(bytes(2 * (frame - out.tell())))
                out.writeframesraw(data)
        out.writeframesraw(bytes(2 * (total * (RATE // 1000) - out.tell())))


def write_tracks(folder, out, timeline, audio, inputs):
    times = timing.durations(timeline)
    total = times["playback_ms"]
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        if audio:
            wav = Path(tmp) / "narration.wav"
            write_audio(folder, wav, timeline, total)
            wav.replace(out / wav.name)
        (out / "subtitles.srt").write_text(timing.srt(timeline), encoding="utf-8")
        save_json(out / "plan.json", {**times, "inputs": inputs, "audio": audio,
                                     "timeline": digest(timeline), "gap_ms": timing.SCENE_GAP_MS})
    return total


def prepare(folder, out, docs, args, stats=None):
    project, board, plan, _ = docs
    recordings = {}
    if stats is not None:
        stats.update(generated=0, cached=0, provided=0, overruns=[])
    piper = None
    if args.narration:
        for scene, track in zip(board["scenes"], plan["scenes"]):
            rate = args.rate if args.rate is not None else scene.get("parameters", {}).get("edge_rate", "+0%")
            for shot, item in zip(scene["shots"], track["shots"]):
                for line, event in zip(shot["narration"], item["speech"]):
                    key = (scene["id"], shot["id"], line["id"])
                    if "audio_path" in event:
                        path = folder / event["audio_path"]
                        if stats is not None:
                            stats["provided"] += 1
                    else:
                        if args.model and piper is None:
                            piper = PiperSpeech(args.model, args.length_scale)
                        engine = piper or EdgeSpeech(args.voice, rate)
                        path = speech_file(folder, key, line["text"], engine, stats)
                    samples = pcm(path)
                    if not samples or not any(samples):
                        raise ValueError(f"空录音 {path}")
                    frames_per_ms = RATE // 1000
                    ms = (len(samples) // 2 + frames_per_ms - 1) // frames_per_ms
                    recordings[key] = (path.relative_to(folder).as_posix(), ms)
                    if stats is not None and ms > event["duration_ms"]:
                        stats["overruns"].append({
                            "id": "/".join(key), "actual_ms": ms, "budget_ms": event["duration_ms"],
                        })
                    print(f"{'/'.join(key)} · {ms} ms（预算 {event['duration_ms']} ms）")
    timeline = timing.retime(plan, recordings) if recordings else plan
    try:
        vp.validate_documents(folder, project, board, timeline)
    except ValueError as exc:
        raise ValueError(f"测时后校验失败：{exc}。请调整旁白或镜头安排，保留思考时间。") from exc
    out.mkdir(parents=True, exist_ok=True)
    schema = os.path.relpath(vp.ROOT / "schemas/timeline.schema.json", out)
    copy = dict(timeline, **{"$schema": schema})
    save_json(out / "timeline.json", copy)
    total = write_tracks(folder, out, copy, bool(recordings), digest(docs))
    return copy, total, bool(recordings)


def load_prepared(folder, out, docs):
    info = vp.read_json(out / "plan.json")
    track = vp.read_json(out / "timeline.json")
    if info["inputs"] != digest(docs) or info["timeline"] != digest(track):
        raise ValueError("源工程或实测时间轴已更新，请重新运行 voice 或 build")
    vp.validate_documents(folder, docs[0], docs[1], track)
    return track, timing.playback_ms(track), info["audio"]


def dimensions(project, preview):
    v = project["video"]
    w, h = v["width"], v["height"]
    if preview:
        scale = min(1, 720 / min(w, h))
        return 2 * round(w * scale / 2), 2 * round(h * scale / 2), 30
    if w % 2 or h % 2:
        raise ValueError("H.264 yuv420p 输出要求宽高均为偶数")
    return w, h, v["fps"]


COVER_SIZES = {"3x4": (1200, 1600), "4x3": (1600, 1200)}


def check_cover(path, size):
    tracks = streams(path)
    if len(tracks) != 1 or (tracks[0].get("codec_name"), tracks[0].get("width"),
                            tracks[0].get("height")) != ("png", *size):
        raise ValueError(f"{path} 应为 {size[0]}×{size[1]} PNG")
    ff("-i", path, "-f", "null", "-")


def cover_text(title, lines, width, height):
    """竖版两行，横版可用三行给右侧主体留出空间。"""
    wide = width > height
    valid_counts = (2, 3) if wide else (2,)
    if len(lines) not in valid_counts or not all(s.strip() for s in lines) or "".join(lines) != title:
        raise ValueError("封面标题竖版两行、横版两或三行，拼接后须与片名及标点完全一致")
    if any(c in title for c in "{}\\"):
        raise ValueError("片名含排版控制字符，请用定制封面")
    x, ys = (100, (167, 352)) if wide else (600, (210, 408))
    # Hiragino Sans GB 的全角字宽约为 ASS 字号的 0.82 倍。
    sizes, line_width = (160, 260 if len(lines[-1]) <= 4 else 205), 1080
    if len(lines) == 3:
        # 太空篇 EP01 横版，标题占左半幅，末行突出问题。
        ys, sizes, line_width = (292, 450, 620), (136, 160, 210), 680
    align = 4 if wide else 5
    header = f"""[Script Info]
PlayResX: {width}
PlayResY: {height}
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    styles, events = [], []
    for i, (line, y, limit) in enumerate(zip(lines, ys, sizes, strict=True)):
        color = "&H004CBCFF" if i == len(lines) - 1 else "&H00F0FAFF"
        # 按全角字符估算行宽，短句限制最大字高。
        size = min(limit, int(line_width / (len(line) * .82)))
        styles.append(f"Style: L{i},Hiragino Sans GB,{size},{color},{color},{color},&H90000000,"
                      f"-1,0,0,0,100,100,1,0,1,{size * .017:.1f},5,{align},0,0,0,1")
        events.append(f"Dialogue: 0,0:00:00.00,0:00:02.00,L{i},,0,0,0,,"
                      f"{{\\pos({x},{y})}}{line}")
    return header.replace("[Events]", "\n".join(styles) + "\n[Events]") + "\n".join(events) + "\n"


def render_cover(folder, base, project, mode="manimgx"):
    """默认用 ManimGX。插画排版和复用定稿均不启动生图服务。"""
    title = project["title"]
    if not title.strip() or any(c in title for c in "/\\\0\r\n"):
        raise ValueError("片名不能包含路径分隔符或换行")
    name = title + ".png"
    preview = base.name == "previews"
    art = folder / "assets/cover"
    published = folder / "output"
    if mode == "reuse":
        for ratio, size in COVER_SIZES.items():
            path = published / ratio / name
            if not path.is_file():
                raise ValueError(f"缺少 {path}，可用 cover 重新制作两张封面")
            check_cover(path, size)
            print(f"复用已校验的封面 · {path}")
        if not preview:
            return
    elif mode == "ai":
        for filename in ("3x4.png", "4x3.png", "title.txt"):
            if not (art / filename).is_file():
                raise ValueError(f"缺少插画封面素材 {art / filename}，请按 docs/production.md 准备")
    elif mode != "manimgx":
        raise ValueError(f"未知封面来源 {mode}")
    base.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        work = Path(tmp)
        for ratio, (width, height) in COVER_SIZES.items():
            dest = work / f"{ratio}.png"
            source = published / ratio / name
            if mode == "ai":
                source = art / f"{ratio}.png"
                title_file = art / "title.txt"
                if ratio == "4x3" and (art / "title-4x3.txt").is_file():
                    title_file = art / "title-4x3.txt"
                lines = title_file.read_text(encoding="utf-8").splitlines()
                (work / "title.ass").write_text(cover_text(title, lines, width, height), encoding="utf-8")
                info = streams(source)[0]
                if info["width"] * height != info["height"] * width:
                    raise ValueError(f"{source} 画幅应为 {ratio}，请重新构图")
                run([binary("ffmpeg"), "-nostdin", "-v", "error", "-xerror", "-y", "-i", source,
                     "-vf", f"scale={width}:{height}:flags=lanczos,ass=title.ass",
                     "-frames:v", "1", "full.png"], cwd=work)
                source = work / "full.png"
            elif mode == "manimgx":
                source = work / "full.png"
                clip = work / f"{ratio}.mp4"
                renderer.render_cover_clip(vp.ROOT, folder, project, width, height, clip)
                ff("-i", clip, "-frames:v", "1", source)
            if preview:
                width, height = width * 3 // 5, height * 3 // 5
                ff("-i", source, "-vf", f"scale={width}:{height}:flags=lanczos", "-frames:v", "1", dest)
            else:
                shutil.copyfile(source, dest)
            check_cover(dest, (width, height))
            (base / ratio).mkdir(exist_ok=True)
        # 任一画幅排版或解码失败，两份原图均不替换。
        for ratio in COVER_SIZES:
            path = (work / f"{ratio}.png").replace(base / ratio / name)
            print(f"独立封面 · {path}")


def duration(scene):
    return sum(s["duration_ms"] for s in scene["shots"])


def check_video(path, size, ms, final=False, audio=False):
    tracks = streams(path)
    video = next((s for s in tracks if s["codec_type"] == "video"), None)
    if not video or [video["width"], video["height"]] != list(size[:2]):
        raise ValueError(f"{path.name} 分辨率与工程不符")
    fps = size[2]
    actual = round(float(video["duration"]) * 1000)
    if not final and any(s["codec_type"] == "audio" for s in tracks):
        raise ValueError(f"{path.name} 分幕视频必须无声")
    # 静止画面会合并成单帧，成片编码时再统一为恒定帧率。
    tolerance = 1000 / fps + 1 if final else max(100, 2000 / fps)
    if abs(actual - ms) > tolerance:
        raise ValueError(f"{path.name} 画面时长 {actual} ms，与时间轴 {ms} ms 不符")
    report = {"width": size[0], "height": size[1], "duration_ms": actual}
    if final:
        rate = float(Fraction(video["avg_frame_rate"]))
        if abs(rate - fps) > 0.001 or abs(float(Fraction(video["r_frame_rate"])) - fps) > 0.001:
            raise ValueError(f"要求恒定 {fps} fps，实际平均帧率 {rate}")
        sound = next((s for s in tracks if s["codec_type"] == "audio"), None)
        if bool(sound) != audio:
            raise ValueError("成片音轨状态不符合预期")
        if sound and abs(float(sound["duration"]) * 1000 - ms) > 50:
            raise ValueError("音轨时长与时间轴偏差超过 50 ms")
        if int(video.get("nb_frames", 0)) != timing.frame_at(ms, fps):
            raise ValueError("实际帧数与时间轴不符")
        report.update(fps=rate, frames=int(video["nb_frames"]), video=video["codec_name"],
                      audio=sound["codec_name"] if sound else None,
                      audio_duration_ms=round(float(sound["duration"]) * 1000) if sound else None)
        ff("-i", path, "-f", "null", "-")
    return report


def render(folder, out, docs, timeline, size, select=None, compose_only=False):
    project, board = docs[:2]
    clips = out / "scenes"
    clips.mkdir(parents=True, exist_ok=True)
    probes = {}
    stale = []
    scene_ids = frozenset(s["id"] for s in board["scenes"])
    if select and select not in scene_ids:
        raise ValueError(f"未找到场景 {select}")
    for scene, track in zip(board["scenes"], timeline["scenes"]):
        sid = scene["id"]
        if select and sid != select:
            continue
        renderer.check_renderer(project, scene)
        request = renderer.SceneRequest(
            root=vp.ROOT, folder=folder, scene_ids=scene_ids, scene=scene, track=track,
            timeline_path=out / "timeline.json", size=size, style=project["style"], art_style=art_style(project),
        )
        clip = clips / f"{sid}.mp4"
        stamp = clips / f"{sid}.json"
        # 仅比较本幕的局部数据。全片时间偏移由后期合成处理。
        # 本地风格保留原签名，切换画风时禁止混用片段。
        inputs = [size, scene, track, request.style, *renderer.dependencies(request)]
        if request.art_style != LOCAL:
            inputs.append(request.art_style)
        signature = digest(inputs)
        if compose_only:
            info = vp.read_json(stamp) if stamp.exists() else {}
            if (not clip.is_file() or info.get("renderer", renderer.NAME) != renderer.NAME
                    or info.get("signature") != signature):
                stale.append(f"{sid} 片段缺失或已过期，请先 render --scene {sid}")
                continue
            check_video(clip, size, duration(track))
            if info.get("probes"):
                probes[sid] = info["probes"]
            continue
        with tempfile.TemporaryDirectory(dir=clips) as tmp:
            target = Path(tmp) / clip.name
            observations = renderer.render(request, target)
            info = check_video(target, size, duration(track))
            if observations:
                probes[sid] = info["probes"] = observations
            for image in Path(tmp).glob("*.png"):
                image.replace(clips / image.name)
            target.replace(clip)
            save_json(stamp, dict(info, renderer=renderer.NAME, art_style=request.art_style, signature=signature))
            print(f"{sid} · {info['duration_ms']} ms · {clip}")
    if stale:
        raise ValueError("\n".join(stale))
    return probes


def compose(out, timeline, audio, size, target, style="light", music=None, music_volume=None):
    args, filters = [], []
    offset = 0
    fps = size[2]
    count = len(timeline["scenes"])
    chain = "[v0]null"
    for i, scene in enumerate(timeline["scenes"]):
        args.extend(["-i", out / "scenes" / f"{scene['scene_id']}.mp4"])
        # 对同一个累计时间取整，避免分幕取整使画面与字幕、旁白渐渐错位。
        start = timing.frame_at(offset, fps)
        fade_start = timing.frame_at(offset - timing.FADE_MS, fps) if i else start
        fade_frames = start - fade_start
        offset += duration(scene)
        end = timing.frame_at(offset, fps)
        frames = end - start
        if frames < 1:
            raise ValueError("场景时长不足一帧")
        if i < count - 1:
            offset += timing.SCENE_GAP_MS
        tail = timing.frame_at(offset, fps) - end
        # 先还原静止尾帧，再用前幕末帧和后幕首帧交叠，不占用正文。
        filters.append(f"[{i}:v]tpad=stop_mode=clone:stop=-1,fps={fps},"
                       f"trim=end_frame={frames},setpts=PTS-STARTPTS,"
                       f"tpad=start_mode=clone:start={fade_frames}:stop_mode=clone:stop={tail},"
                       f"setpts=N[v{i}]")
        if i:
            if fade_frames < 1:
                raise ValueError("当前帧率不足以显示 0.3 秒交叉淡化")
            previous = "v0" if i == 1 else f"mix{i-1}"
            chain = (f"[{previous}][v{i}]xfade=transition=fade:"
                     f"duration={fade_frames / fps:.9f}:offset={fade_start / fps:.9f}")
            if i < count - 1:
                filters.append(chain + f"[mix{i}]")
    sound = None
    if audio:
        args.extend(["-i", out / "narration.wav"])
        # 只在合成时加一次增益，保留原录音和缓存的电平。
        filters.append(f"[{count}:a:0]volume={VOICE_GAIN_DB}dB[voice]")
        sound = "[voice]"
    if music:
        args.extend(["-i", music])
        gain = music_volume if music_volume is not None else DEFAULT_MUSIC_VOLUME
        # 循环已解码的采样，按全片时长裁剪，保留原曲的音量变化。
        samples = offset * (RATE // 1000)
        filters.append(
            f"[{count + int(audio)}:a:0]aresample={RATE},aloop=loop=-1:size={samples},"
            f"atrim=end_sample={samples},asetpts=N/SR/TB,aformat=channel_layouts=stereo,volume={gain}[bgm]")
        sound = "[bgm]"
        if audio:
            filters.append("[voice]pan=stereo|c0=c0|c1=c0[stereo]")
            filters.append("[stereo][bgm]amix=inputs=2:duration=first:normalize=0[mix]")
            sound = "[mix]"
    if audio:
        filters.append(f"{sound}alimiter=limit=0.95:level=0:latency=1[limited]")
        sound = "[limited]"
    # 在输出目录内使用固定相对文件名，避免转义用户路径中的空格、冒号和引号。
    if timing.srt(timeline):
        layout = layout_for(*size[:2])
        options = layout.subtitle_style(size[0] / size[1], theme_for(style))
        chain += f",subtitles=filename=subtitles.srt:force_style='{options}'"
    filters.append(chain + "[final]")
    args.extend(["-filter_complex", ";".join(filters), "-map", "[final]"])
    if sound:
        args.extend(["-map", sound, "-c:a", "aac", "-b:a", "160k"])
    run([binary("ffmpeg"), "-nostdin", "-v", "error", "-xerror", "-y", *args,
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(fps), "-preset", "veryfast",
         "-crf", "17", "-movflags", "+faststart", target], cwd=out)


def movie_gap(video, timeline, previous, plan):
    """音乐版和基础版可能制作于不同日期，优先使用该成片自己的记录。"""
    if video.get("duration_basis", "content") == "content":
        recorded = previous.get("timeline_ms")
        if recorded == timing.durations(timeline)["content_ms"]:
            return 0
        if recorded is None and not plan.get("gap_ms"):
            return 0
    return timing.SCENE_GAP_MS


def quality(movie, board, timeline, gap, size, probes, summary=False):
    dest = movie.parent
    path = dest / "subtitles.srt"
    subtitles = path.read_text(encoding="utf-8") if path.is_file() else None
    report = video_quality.inspect_movie(board, timeline, gap, size, probes, subtitles)
    report["file"] = movie.name
    (dest / "quality").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        for item in report["checks"]:
            path = dest / item["evidence"]
            target = Path(tmp) / path.name
            if not target.exists():
                # 在相邻两帧之间寻址，取首个时间戳不早于该位置的完整帧。
                seek = max(0, item["frame"] - .5) / size[2]
                ff("-ss", f"{seek:.9f}", "-i", movie, "-frames:v", "1", target)
                if not target.is_file():
                    raise ValueError(f"无法提取证据帧 {item['frame']}")
            if not summary and item["status"] == "fail":
                print(f"{item['scene_id']}/{item['shot_id']} · {item['playback_ms']} ms "
                      f"· {item['kind']} · {path}")
        for image in Path(tmp).glob("*.png"):
            image.replace(dest / "quality" / image.name)
    save_json(dest / "quality.json", report)
    if summary:
        vp.print_summary(video_quality.summary(report, dest / "quality.json"))
    else:
        print(f"{timing.duration_summary(report)}\n质量检查 · {report['errors']} 项异常 · 仍需人工审片 · {dest / 'quality.json'}")
    if report["errors"]:
        raise ValueError("请根据质量报告修复并复查")


def execute(args):
    if args.command == "catalog":
        return video_catalog.refresh(vp.ROOT, streams)
    if args.command == "doctor":
        return doctor(args.voice, args.check_voice)
    folder = args.folder.resolve()
    base = folder / ("previews" if args.preview else "output")
    if args.command == "cover":
        project = vp.read_json(folder / "project.json")
        vp.check_schema("project", project)
        return render_cover(folder, base, project, args.cover_source or "manimgx")
    docs = vp.validate(folder)
    project = docs[0]
    if args.command in ("build", "render", "compose"):
        # 在制作封面、配音或载入旧计划之前，定位不支持的幕级配置。
        for scene in docs[1]["scenes"]:
            if args.command != "render" or not args.scene or args.scene == scene["id"]:
                renderer.check_renderer(project, scene)
    if args.command in ("build", "compose") and not args.preview:
        # 在写入封面、语音和成片之前检查。预览阶段允许试画尚未登记的组件。
        try:
            component_catalog.check(docs[1])
        except (OSError, SyntaxError, ValueError) as exc:
            raise ValueError(f"组件库检查失败，请按 docs/components.md 修复：{exc}") from exc
    size = dimensions(project, args.preview)
    out = base if args.narration else base / "silent"
    music = default_music(args.music_file) if args.music and args.command in ("build", "compose") else None
    if args.command == "build" and args.cover:
        # 重做正片时保留已选定的封面。单独运行 cover 则按源码重新出图。
        mode = args.cover_source
        if mode is None:
            name = project["title"] + ".png"
            existing = any((folder / "output" / ratio / name).exists() for ratio in COVER_SIZES)
            mode = "reuse" if existing else "manimgx"
        render_cover(folder, base, project, mode)
    if args.command in ("voice", "build"):
        speech = {} if args.summary else None
        timeline, total, audio = prepare(folder, out, docs, args, speech)
    else:
        timeline, total, audio = load_prepared(folder, out, docs)
    if args.command == "voice":
        print(f"时间轴与字幕 · {timing.duration_summary(timing.durations(timeline))} · {out}")
        if args.summary:
            return out, dict(speech=speech, **timing.durations(timeline), timeline=str(out / "timeline.json"))
        return
    if args.command == "render":
        return render(folder, out, docs, timeline, size, args.scene)
    # 音乐只影响合成。复用同一套时间轴、字幕与画面，单独保存音乐版。
    destination = base / ("narration-music" if audio else "music-only") if args.music else out
    movie = destination / f"{project['project_id']}.mp4"
    has_sound = audio or args.music
    report_path = destination / "verify.json"
    plan = vp.read_json(out / "plan.json")
    gap = timing.SCENE_GAP_MS
    if args.command in ("verify", "quality", "subtitles"):
        previous = vp.read_json(report_path) if report_path.exists() else {}
        gap = movie_gap(project["video"], timeline, previous, plan)
        if args.command == "subtitles":
            destination.mkdir(exist_ok=True)
            (destination / "subtitles.srt").write_text(timing.srt(timeline, gap), encoding="utf-8")
            return
        total = timing.durations(timeline, gap)["playback_ms"]
        report = check_video(movie, size, total, True, has_sound)
        probes = previous.get("probes", {})
        if probes and (previous.get("movie_sha256") != file_digest(movie)
                       or previous.get("timeline") != digest(timeline)
                       or previous.get("inputs") != plan["inputs"]):
            raise ValueError("成片或工程与检查点记录不符，请重新合成")
        if args.command == "quality":
            return quality(movie, docs[1], timeline, gap, size, probes, args.summary)
    else:
        probes = render(folder, out, docs, timeline, size, compose_only=args.command == "compose")
        # 仅在显式重合成旧工程时，按新转场重新排布已有录音和字幕。
        gap_ms = plan.get("gap_ms", 0)
        subtitles = (out / "subtitles.srt").read_text(encoding="utf-8")
        if subtitles not in (timing.srt(timeline, gap_ms), timing.srt(timeline)):
            raise ValueError("SRT 与时间轴不一致，请重新生成字幕")
        if gap_ms != timing.SCENE_GAP_MS:
            write_tracks(folder, out, timeline, audio, digest(docs))
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            target = Path(tmp) / movie.name
            compose(out, timeline, audio, size, target, project["style"], music, args.music_volume)
            report = check_video(target, size, total, True, has_sound)
            if music:
                destination.mkdir(exist_ok=True)
                shutil.copyfile(out / "subtitles.srt", destination / "subtitles.srt")
            target.replace(movie)
    if probes:
        checksum = previous["movie_sha256"] if args.command == "verify" else file_digest(movie)
        report.update(probes=probes, movie_sha256=checksum,
                      timeline=digest(timeline), inputs=plan["inputs"])
    report.update(timing.durations(timeline, gap), file=movie.name, narration=audio, music=args.music,
                  duration_basis=project["video"].get("duration_basis", "content"),
                  scenes=len(timeline["scenes"]), timeline_ms=total,
                  captions=sum(len(shot["captions"]) for _, _, shot in timing.shots(timeline)))
    save_json(report_path, report)
    print(f"全片解码及规格检查通过 · {movie}\n{timing.duration_summary(report)} · 实测 {report['duration_ms']} ms · {report_path}")
    if not args.preview and args.command in ("build", "compose") and folder.parent == vp.ROOT / "projects":
        try:
            video_catalog.refresh(vp.ROOT, streams)
        except (OSError, ValueError) as exc:
            print(f"视频已保存，目录更新失败，请重试 catalog · {exc}", file=sys.stderr)
    if args.command == "build" and args.summary:
        return destination, {
            "speech": speech, "rendered": report["scenes"], "playback_ms": total,
            "file": movie.name, "report": str(report_path),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("catalog", help="重新扫描本机正片，更新 VIDEOS.md")
    for name, description in [
        ("cover", "制作 3:4 和 4:3 两张独立封面 PNG"),
        ("doctor", "检查工具、默认语音和编码器"), ("voice", "配音、测时、生成时间轴与 SRT"),
        ("render", "渲染画面，可用 --scene 指定一幕"), ("subtitles", "从制作时间轴重新导出字幕"),
        ("compose", "复用各幕画面合成并验证"), ("verify", "核对规格并完整解码"),
        ("quality", "检查文字、读数和字幕，按成片时间导出证据帧"),
        ("build", "从场景源码和工程文件开始全量制作")
    ]:
        p = commands.add_parser(name, help=description)
        if name != "doctor":
            p.add_argument("folder", type=Path)
            preview_help = "仅输出 720×960 和 960×720 两张预览 PNG" if name == "cover" else "短边最多 720 px，30 fps"
            p.add_argument("--preview", action="store_true", help=preview_help)
        if name in ("cover", "build"):
            group = p.add_mutually_exclusive_group()
            group.add_argument("--cover-source", choices=("manimgx", "ai", "reuse"),
                               help="新制默认 ManimGX，ai 使用已准备的插画，reuse 复用双版定稿。build 默认保留已有定稿")
            if name == "build":
                group.add_argument("--no-cover", action="store_false", dest="cover", help="跳过独立封面，保留已有图片")
        if name not in ("doctor", "cover"):
            p.add_argument("--narration", action=argparse.BooleanOptionalAction,
                           help="默认按分镜配音，合成时人声 +1 dB，关闭时沿用源时间轴与字幕")
            p.add_argument("--music", action=argparse.BooleanOptionalAction,
                           help="默认开启配乐，使用 music/periodic.mp3")
            p.add_argument("--silent", action="store_true", help="无声版，等同 --no-narration --no-music")
        if name in ("build", "compose"):
            p.add_argument("--music-file", type=Path, help="本次合成指定其他配乐路径")
            p.add_argument("--music-volume", type=float, help="配乐音量倍率 (0, 1]，默认 0.40")
        if name in ("build", "voice", "doctor"):
            p.add_argument("--voice", default=DEFAULT_VOICE, help="Edge TTS 音色，默认 %(default)s")
        if name == "doctor":
            p.add_argument("--check-voice", action="store_true", help="联网试读固定短句，验证 Edge TTS")
        if name in ("quality", "voice", "build"):
            p.add_argument("--summary", action="store_true", help="标准输出只显示 JSON 摘要，完整结果留在本地")
        if name in ("build", "voice"):
            p.add_argument("--rate", help="Edge TTS 语速，如 --rate=+10%% 或 --rate=-5%%，覆盖各幕 parameters.edge_rate，默认 +0%%")
            p.add_argument("--model", type=Path, help="可选 Piper ONNX 模型，旁边需有 .onnx.json")
            p.add_argument("--length-scale", type=float, default=1.0, help="Piper 全片发音时长系数")
        if name == "render":
            p.add_argument("--scene")
    args = parser.parse_args()
    if args.command not in ("doctor", "cover", "catalog"):
        if args.silent and (args.music or args.narration):
            parser.error("--silent 不能开启音乐或旁白，纯音乐版请用 --no-narration --music")
        if args.narration is None:
            args.narration = not args.silent
        if args.music is None:
            args.music = not args.silent
    if args.command in ("build", "compose"):
        if not args.music and (args.music_file is not None or args.music_volume is not None):
            parser.error("关闭配乐时不能指定 --music-file 或 --music-volume")
        if args.music_volume is not None and not 0 < args.music_volume <= 1:
            parser.error("--music-volume 需大于 0、不超过 1")
    if args.command in ("build", "voice"):
        if args.model and (args.rate is not None or not args.narration):
            parser.error("--model 不能与 --rate、--no-narration 或 --silent 一起使用")
        if not 0 < args.length_scale < float("inf") or (not args.model and args.length_scale != 1.0):
            parser.error("--length-scale 仅适用于 Piper 模型，须为有限正数")
    try:
        if args.command in ("voice", "build") and args.summary:
            # 仅收集主控原有的逐句、逐幕输出。底层媒体进程的日志仍由 run 处理。
            log = io.StringIO()
            try:
                with contextlib.redirect_stdout(log):
                    destination, summary = execute(args)
            except (OSError, ValueError, wave.Error):
                print(log.getvalue()[-1800:], file=sys.stderr, end="")
                raise
            path = destination / f"{args.command}.log"
            path.write_text(log.getvalue(), encoding="utf-8")
            vp.print_summary(dict(summary, log=str(path)))
        else:
            execute(args)
    except (OSError, ValueError, wave.Error) as exc:
        parser.exit(1, f"制作失败：{exc}\n")


if __name__ == "__main__":
    main()

# /// script
# requires-python = ">=3.11"
# dependencies = ["jsonschema==4.26.0", "ffmpeg-binaries==1.1.0"]
# ///
"""本地制作教学视频。默认从项目读取，写入 output/，预览单独写入 previews/。"""
import argparse
import ast
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import wave
from fractions import Fraction
from pathlib import Path

if __package__:
    from . import video_catalog, video_project as vp, video_timing as timing
else:
    import video_catalog
    import video_project as vp
    import video_timing as timing
    sys.path.insert(0, str(vp.ROOT))

from styles.classroom import layout_for, theme_for

RATE = 48000
MUSIC_DIR = vp.ROOT / "music"
MUSIC_FORMATS = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus", ".aiff"}


def binary(name):
    if name in ("ffmpeg", "ffprobe"):
        override = os.environ.get(name.upper())
        if override:
            return override
        try:
            import ffmpeg
            bundled = getattr(ffmpeg, name.upper() + "_PATH", None)
            if bundled:
                return str(bundled)
        except ImportError:
            pass
    path = shutil.which(name)
    if not path:
        raise ValueError(f"找不到 {name}，请参考 docs/production.md")
    return path


def run(command, **kwargs):
    proc = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kwargs)
    if proc.returncode:
        detail = (proc.stdout + proc.stderr).decode(errors="replace")[-1800:]
        raise ValueError(f"{Path(command[0]).name} 失败 ({proc.returncode})\n{detail}")
    return proc.stdout


def ff(*args):
    return run([binary("ffmpeg"), "-nostdin", "-v", "error", "-xerror", "-y", *args])


def streams(path):
    return json.loads(run([binary("ffprobe"), "-v", "error", "-show_streams",
                           "-of", "json", path]))["streams"]


def default_music():
    files = [p for p in MUSIC_DIR.glob("*") if not p.name.startswith(".")
             and p.suffix.lower() in MUSIC_FORMATS and p.is_file()]
    if not files:
        raise ValueError(f"请将一首背景音乐（如 MP3、WAV、M4A）放入 {MUSIC_DIR}")
    if len(files) > 1:
        raise ValueError(f"{MUSIC_DIR} 中有多首背景音乐，请只保留一首")
    path = files[0]
    if not any(s["codec_type"] == "audio" for s in streams(path)):
        raise ValueError(f"背景音乐没有音轨：{path}")
    return path


def doctor(voice):
    problems = []
    for name in ("manimgx", "ffmpeg", "ffprobe", "say"):
        try:
            exe = binary(name)
            if name == "say":
                lines = run([exe, "-v", "?"]).decode().splitlines()
                if not any(line.startswith(voice + " ") for line in lines):
                    raise ValueError(f"未找到语音 {voice}")
                version = voice
            else:
                flag = "--version" if name == "manimgx" else "-version"
                version = run([exe, flag]).decode().splitlines()[0]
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


def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


class PiperSpeech:
    """一次制作只载入一次模型，缓存区分模型、配置和朗读速度。"""
    def __init__(self, model, length_scale):
        from importlib.metadata import version
        try:
            from piper_tts import PiperVoice, SynthesisConfig
        except ImportError as exc:
            raise ValueError("使用 --model 时请运行 uv run --with piper-tts==1.9.1 scripts/video_build.py …") from exc
        config = Path(str(model) + ".json")
        with model.open("rb") as stream:
            checksum = hashlib.file_digest(stream, "sha256").hexdigest()
        self.key = ["piper", version("piper-tts"), checksum, digest(vp.read_json(config)), length_scale]
        self.voice = PiperVoice.load(model, config_path=config)
        self.options = SynthesisConfig(length_scale=length_scale)

    def write(self, text, path):
        with wave.open(str(path), "wb") as out:
            self.voice.synthesize_wav(text, out, syn_config=self.options)


def speech_file(folder, key, text, voice, rate, piper=None):
    sid, shot, ref = key
    cache = folder / "audio" / "generated" / sid / shot
    identity = [text, piper.key] if piper else [text, voice, rate]
    path = cache / f"{ref}-{digest(identity)[:16]}.wav"
    if not path.resolve().is_relative_to(folder / "audio"):
        raise ValueError("语音缓存路径超出工程 audio/ 目录")
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            new = Path(tmp) / "speech.wav"
            if piper:
                piper.write(text, new)
            else:
                cmd = [binary("say"), "-v", voice, "-o", new, "--data-format=LEI16@48000"]
                if rate:
                    cmd.extend(["-r", str(rate)])
                run(cmd, input=text.encode("utf-8"))
            if not new.exists() or new.stat().st_size < 44:
                raise ValueError(f"没有生成配音 {key}")
            new.replace(path)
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
    total = timing.playback_ms(timeline)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        if audio:
            wav = Path(tmp) / "narration.wav"
            write_audio(folder, wav, timeline, total)
            wav.replace(out / wav.name)
        (out / "subtitles.srt").write_text(timing.srt(timeline), encoding="utf-8")
        save_json(out / "plan.json", {"inputs": inputs, "audio": audio,
                                     "timeline": digest(timeline), "gap_ms": timing.SCENE_GAP_MS})
    return total


def say_rate(scene, override):
    rate = override if override is not None else scene.get("parameters", {}).get("say_rate")
    if rate is not None and (type(rate) is not int or rate <= 0):
        raise ValueError(f"{scene['id']} 的 say_rate 必须是正整数")
    return rate


def prepare(folder, out, docs, args):
    project, board, plan, _ = docs
    recordings = {}
    piper = None
    if args.narration:
        for scene, track in zip(board["scenes"], plan["scenes"]):
            for shot, item in zip(scene["shots"], track["shots"]):
                for line, event in zip(shot["narration"], item["speech"]):
                    key = (scene["id"], shot["id"], line["id"])
                    if "audio_path" in event:
                        path = folder / event["audio_path"]
                    else:
                        if getattr(args, "model", None) and piper is None:
                            piper = PiperSpeech(args.model, args.length_scale)
                        rate = None if piper else say_rate(scene, args.rate)
                        path = speech_file(folder, key, line["text"], args.voice, rate, piper)
                    samples = pcm(path)
                    if not samples or not any(samples):
                        raise ValueError(f"空录音 {path}")
                    frames_per_ms = RATE // 1000
                    ms = (len(samples) // 2 + frames_per_ms - 1) // frames_per_ms
                    recordings[key] = (path.relative_to(folder).as_posix(), ms)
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
                scene = folder / "cover.py"
                if not scene.is_file():
                    scene = vp.ROOT / "components/cover.py"
                env = dict(os.environ, VIDEO_PROJECT=str(folder / "project.json"),
                           VIDEO_STYLE=project["style"], PYTHONDONTWRITEBYTECODE="1")
                env["PYTHONPATH"] = os.pathsep.join(filter(None, [str(vp.ROOT), env.get("PYTHONPATH")]))
                clip = work / f"{ratio}.mp4"
                run([binary("manimgx"), "render", scene, "-o", clip, "-r", f"{width}x{height}",
                     "--fps", "1", "--crf", "1"], env=env)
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
    # ManimGX 的静止画面会合并成单帧，成片编码时再统一为恒定帧率。
    tolerance = 1000 / fps + 1 if final else max(100, 2000 / fps)
    if abs(actual - ms) > tolerance:
        raise ValueError(f"{path.name} 画面时长 {actual} ms，与时间轴 {ms} ms 不符")
    report = dict(width=size[0], height=size[1], duration_ms=actual)
    if final:
        rate = float(Fraction(video["avg_frame_rate"]))
        if abs(rate - fps) > 0.001 or abs(float(Fraction(video["r_frame_rate"])) - fps) > 0.001:
            raise ValueError(f"要求恒定 {fps} fps，实际平均帧率 {rate}")
        sound = next((s for s in tracks if s["codec_type"] == "audio"), None)
        if bool(sound) != audio:
            raise ValueError("成片音轨状态不符合预期")
        if sound and abs(float(sound["duration"]) * 1000 - ms) > 50:
            raise ValueError("音轨时长与时间轴偏差超过 50 ms")
        if int(video.get("nb_frames", 0)) != round(ms * fps / 1000):
            raise ValueError("实际帧数与时间轴不符")
        report.update(fps=rate, frames=int(video["nb_frames"]), video=video["codec_name"],
                      audio=sound["codec_name"] if sound else None,
                      audio_duration_ms=round(float(sound["duration"]) * 1000) if sound else None)
        ff("-i", path, "-f", "null", "-")
    return report


def library_sources(sources, root):
    """沿场景和本课共用文件的绝对导入追踪公共 Python 源码。"""
    found = {}
    pending = list(sources)
    while pending:
        path = pending.pop()
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"), filename=str(path))):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and not node.level and node.module:
                names = [node.module, *(f"{node.module}.{a.name}" for a in node.names)]
            else:
                continue
            for name in names:
                parts = name.split(".")
                if parts[0] not in ("components", "styles"):
                    continue
                for i in range(1, len(parts) + 1):
                    module = root.joinpath(*parts[:i])
                    file = module / "__init__.py" if module.is_dir() else module.with_suffix(".py")
                    key = file.relative_to(root).as_posix()
                    if key not in found and file.is_file():
                        found[key] = digest(file.read_text(encoding="utf-8"))
                        pending.append(file)
    return found


def render(folder, out, docs, timeline, size, select=None, compose_only=False):
    project, board = docs[:2]
    clips = out / "scenes"
    clips.mkdir(parents=True, exist_ok=True)
    scene_ids = {s["id"] for s in board["scenes"]}
    shared = {p.name: digest(p.read_text(encoding="utf-8"))
              for p in (folder / "scenes").glob("*.py") if p.stem not in scene_ids}
    if select and select not in scene_ids:
        raise ValueError(f"未找到场景 {select}")
    for scene, track in zip(board["scenes"], timeline["scenes"]):
        sid = scene["id"]
        if select and sid != select:
            continue
        if scene.get("renderer", project["renderer"]) != "manimgx":
            raise ValueError(f"{sid} 目前只能渲染 ManimGX 场景")
        src = folder / "scenes" / f"{sid}.py"
        if not src.is_file():
            raise ValueError(f"缺少场景源码 {src}，请按分镜编写后再渲染")
        clip = clips / f"{sid}.mp4"
        stamp = clips / f"{sid}.json"
        # 仅比较本幕的局部数据。全片时间偏移由后期合成处理。
        library = library_sources([src, *(src.parent / name for name in shared)], vp.ROOT)
        signature = digest([size, scene, track, project["style"], shared, src.read_text(encoding="utf-8"), library])
        if compose_only:
            if not stamp.exists() or vp.read_json(stamp)["signature"] != signature:
                raise ValueError(f"{sid} 片段缺失或已过期，请先 render --scene {sid}")
            check_video(clip, size, duration(track))
            continue
        w, h, fps = size
        with tempfile.TemporaryDirectory(dir=clips) as tmp:
            target = Path(tmp) / clip.name
            env = dict(os.environ, VIDEO_TIMELINE=str(out / "timeline.json"),
                       VIDEO_SCENE=sid, VIDEO_STYLE=project["style"],
                       VIDEO_PARAMETERS=json.dumps(scene.get("parameters", {})),
                       PYTHONDONTWRITEBYTECODE="1")
            env["PYTHONPATH"] = os.pathsep.join(filter(None, [str(vp.ROOT), env.get("PYTHONPATH")]))
            run([binary("manimgx"), "render", src, "-o", target, "-r", f"{w}x{h}",
                 "--fps", str(round(fps)), "--preset", "veryfast", "--crf", "17"], env=env)
            info = check_video(target, size, duration(track))
            for image in Path(tmp).glob("*.png"):
                image.replace(clips / image.name)
            target.replace(clip)
            save_json(stamp, dict(info, signature=signature))
            print(f"{sid} · {info['duration_ms']} ms · {clip}")


def compose(out, timeline, audio, size, target, style="light", music=None, music_volume=None):
    args, filters = [], []
    offset = 0
    fps = size[2]
    count = len(timeline["scenes"])
    chain = "[v0]null"
    for i, scene in enumerate(timeline["scenes"]):
        args.extend(["-i", out / "scenes" / f"{scene['scene_id']}.mp4"])
        # 对同一个累计时间取整，避免分幕取整使画面与字幕、旁白渐渐错位。
        start = round(offset * fps / 1000)
        fade_start = round((offset - timing.FADE_MS) * fps / 1000) if i else start
        fade_frames = start - fade_start
        offset += duration(scene)
        end = round(offset * fps / 1000)
        frames = end - start
        if frames < 1:
            raise ValueError("场景时长不足一帧")
        if i < count - 1:
            offset += timing.SCENE_GAP_MS
        tail = round(offset * fps / 1000) - end
        # 先还原 ManimGX 的静止尾帧，再用前幕末帧和后幕首帧交叠，不占用正文。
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
    if audio:
        args.extend(["-i", out / "narration.wav"])
    sound = f"{count}:a:0" if audio else None
    if music:
        args.extend(["-i", music])
        gain = music_volume if music_volume is not None else (0.15 if audio else 0.35)
        # 循环已解码的采样，按全片时长裁剪，保留原曲的音量变化。
        samples = offset * (RATE // 1000)
        filters.append(
            f"[{count + int(audio)}:a:0]aresample={RATE},aloop=loop=-1:size={samples},"
            f"atrim=end_sample={samples},asetpts=N/SR/TB,aformat=channel_layouts=stereo,volume={gain}[bgm]")
        if audio:
            filters.append(f"[{sound}]pan=stereo|c0=c0|c1=c0[voice]")
            filters.append("[voice][bgm]amix=inputs=2:duration=first:normalize=0,"
                           "alimiter=limit=0.95:level=0:latency=1[mix]")
        sound = "[mix]" if audio else "[bgm]"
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


def execute(args):
    if args.command == "catalog":
        return video_catalog.refresh(vp.ROOT, streams)
    if args.command == "doctor":
        return doctor(args.voice)
    folder = args.folder.resolve()
    base = folder / ("previews" if args.preview else "output")
    if args.command == "cover":
        project = vp.read_json(folder / "project.json")
        vp.check_schema("project", project)
        return render_cover(folder, base, project, args.cover_source or "manimgx")
    docs = vp.validate(folder)
    project = docs[0]
    size = dimensions(project, args.preview)
    out = base if args.narration else base / "silent"
    music = default_music() if args.music and args.command in ("build", "compose") else None
    if args.command == "build" and args.cover:
        # 重做正片时保留已选定的封面。单独运行 cover 则按源码重新出图。
        mode = args.cover_source
        if mode is None:
            name = project["title"] + ".png"
            existing = any((folder / "output" / ratio / name).exists() for ratio in COVER_SIZES)
            mode = "reuse" if existing else "manimgx"
        render_cover(folder, base, project, mode)
    if args.command in ("voice", "build"):
        timeline, total, audio = prepare(folder, out, docs, args)
    else:
        timeline, total, audio = load_prepared(folder, out, docs)
    if args.command == "voice":
        print(f"时间轴与字幕 · {total} ms · {out}")
        return
    if args.command == "subtitles":
        (out / "subtitles.srt").write_text(timing.srt(timeline), encoding="utf-8")
        return
    if args.command == "render":
        return render(folder, out, docs, timeline, size, args.scene)
    # 音乐只影响合成。复用同一套时间轴、字幕与画面，单独保存音乐版。
    destination = base / ("narration-music" if audio else "music-only") if args.music else out
    movie = destination / f"{project['project_id']}.mp4"
    has_sound = audio or args.music
    if args.command == "verify":
        # 旧成片仍按制作时的无转场时长检查，单独验证不更新其音画素材。
        report_path = destination / "verify.json"
        content_ms = total - (len(timeline["scenes"]) - 1) * timing.SCENE_GAP_MS
        if report_path.exists() and vp.read_json(report_path).get("timeline_ms") == content_ms:
            total = content_ms
        report = check_video(movie, size, total, True, has_sound)
    else:
        render(folder, out, docs, timeline, size, compose_only=args.command == "compose")
        # 仅在显式重合成旧工程时，按新转场重新排布已有录音和字幕。
        gap_ms = vp.read_json(out / "plan.json").get("gap_ms", 0)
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
    report.update(file=movie.name, narration=audio, music=args.music,
                  scenes=len(timeline["scenes"]), timeline_ms=total,
                  captions=sum(len(shot["captions"]) for _, _, shot in timing.shots(timeline)))
    save_json(destination / "verify.json", report)
    print(f"全片解码及规格检查通过 · {movie}\n{report}")
    if not args.preview and args.command in ("build", "compose") and folder.parent == vp.ROOT / "projects":
        try:
            video_catalog.refresh(vp.ROOT, streams)
        except (OSError, ValueError) as exc:
            print(f"视频已保存，目录更新失败，请重试 catalog · {exc}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("catalog", help="重新扫描本机正片，更新 VIDEOS.md")
    for name, description in [
        ("cover", "制作 3:4 和 4:3 两张独立封面 PNG"),
        ("doctor", "检查工具、默认语音和编码器"), ("voice", "配音、测时、生成时间轴与 SRT"),
        ("render", "渲染画面，可用 --scene 指定一幕"), ("subtitles", "从制作时间轴重新导出字幕"),
        ("compose", "复用各幕画面合成并验证"), ("verify", "核对规格并完整解码"),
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
                           help="按分镜配音（默认开启），关闭时沿用源时间轴与字幕")
            p.add_argument("--music", action=argparse.BooleanOptionalAction, default=False,
                           help="合成时加入 music/ 下唯一的背景音乐（默认关闭）")
            p.add_argument("--silent", action="store_true", help="无声版，等同 --no-narration --no-music")
        if name in ("build", "compose"):
            p.add_argument("--music-volume", type=float, help="配乐音量倍率 (0, 1]，有旁白默认 0.15，纯音乐 0.35")
        if name in ("build", "voice", "doctor"):
            p.add_argument("--voice", default="Tingting")
        if name in ("build", "voice"):
            p.add_argument("--rate", type=int, help="覆盖各幕 parameters.say_rate，均未设置时跟随系统")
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
    if args.command in ("build", "compose") and args.music_volume is not None:
        if not args.music or not 0 < args.music_volume <= 1:
            parser.error("--music-volume 需与 --music 一起使用，且大于 0、不超过 1")
    if args.command in ("build", "voice"):
        if args.model and (args.rate is not None or not args.narration):
            parser.error("--model 不能与 --rate、--no-narration 或 --silent 一起使用")
        if not 0 < args.length_scale < float("inf") or (not args.model and args.length_scale != 1.0):
            parser.error("--length-scale 仅适用于 Piper 模型，须为有限正数")
    try:
        execute(args)
    except (OSError, ValueError, wave.Error) as exc:
        parser.exit(1, f"制作失败：{exc}\n")


if __name__ == "__main__":
    main()

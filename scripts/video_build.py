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
    from . import video_project as vp, video_timing as timing
else:
    import video_project as vp
    import video_timing as timing
    sys.path.insert(0, str(vp.ROOT))

from styles.classroom import layout_for, theme_for

RATE = 48000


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


def say_rate(scene, override):
    rate = override if override is not None else scene.get("parameters", {}).get("say_rate")
    if rate is not None and (type(rate) is not int or rate <= 0):
        raise ValueError(f"{scene['id']} 的 say_rate 必须是正整数")
    return rate


def prepare(folder, out, docs, args):
    project, board, plan, total = docs
    recordings = {}
    piper = None
    if not args.silent:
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
        _, _, _, total = vp.validate_documents(folder, project, board, timeline)
    except ValueError as exc:
        raise ValueError(f"测时后校验失败：{exc}。请调整旁白或镜头安排，保留思考时间。") from exc
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        if recordings:
            wav = Path(tmp) / "narration.wav"
            write_audio(folder, wav, timeline, total)
            wav.replace(out / wav.name)
        schema = os.path.relpath(vp.ROOT / "schemas/timeline.schema.json", out)
        copy = dict(timeline, **{"$schema": schema})
        save_json(out / "timeline.json", copy)
        (out / "subtitles.srt").write_text(timing.srt(timeline), encoding="utf-8")
        save_json(out / "plan.json", {"inputs": digest(docs), "audio": bool(recordings),
                                     "timeline": digest(copy)})
    return copy, total, bool(recordings)


def load_prepared(folder, out, docs):
    info = vp.read_json(out / "plan.json")
    track = vp.read_json(out / "timeline.json")
    if info["inputs"] != digest(docs) or info["timeline"] != digest(track):
        raise ValueError("源工程或实测时间轴已更新，请重新运行 voice 或 build")
    _, _, _, total = vp.validate_documents(folder, docs[0], docs[1], track)
    return track, total, info["audio"]


def dimensions(project, preview):
    v = project["video"]
    w, h = v["width"], v["height"]
    if preview:
        scale = min(1, 720 / min(w, h))
        return 2 * round(w * scale / 2), 2 * round(h * scale / 2), 30
    if w % 2 or h % 2:
        raise ValueError("H.264 yuv420p 输出要求宽高均为偶数")
    return w, h, v["fps"]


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


def compose(out, timeline, audio, size, target, style="light"):
    args, filters = [], []
    offset = 0
    fps = size[2]
    for i, scene in enumerate(timeline["scenes"]):
        args.extend(["-i", out / "scenes" / f"{scene['scene_id']}.mp4"])
        start = round(offset * fps / 1000)
        offset += duration(scene)
        frames = round(offset * fps / 1000) - start
        if frames < 1:
            raise ValueError("场景时长不足一帧")
        # ManimGX 可能仅编码一张持续数秒的尾帧。先补齐静止画面，再按累计帧边界裁剪。
        filters.append(f"[{i}:v]tpad=stop_mode=clone:stop=-1,fps={fps},"
                       f"trim=end_frame={frames},setpts=PTS-STARTPTS[v{i}]")
    count = len(timeline["scenes"])
    chain = "".join(f"[v{i}]" for i in range(count)) + f"concat=n={count}:v=1:a=0"
    if audio:
        args.extend(["-i", out / "narration.wav"])
    # 在输出目录内使用固定相对文件名，避免转义用户路径中的空格、冒号和引号。
    if timing.srt(timeline):
        layout = layout_for(*size[:2])
        options = layout.subtitle_style(size[0] / size[1], theme_for(style))
        chain += f",subtitles=filename=subtitles.srt:force_style='{options}'"
    filters.append(chain + "[final]")
    args.extend(["-filter_complex", ";".join(filters), "-map", "[final]"])
    if audio:
        args.extend(["-map", f"{count}:a", "-c:a", "aac", "-b:a", "160k"])
    run([binary("ffmpeg"), "-nostdin", "-v", "error", "-xerror", "-y", *args,
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(fps), "-preset", "veryfast",
         "-crf", "17", "-movflags", "+faststart", target], cwd=out)


def execute(args):
    if args.command == "doctor":
        return doctor(args.voice)
    folder = args.folder.resolve()
    docs = vp.validate(folder)
    project = docs[0]
    size = dimensions(project, args.preview)
    out = folder / ("previews" if args.preview else "output")
    if args.silent:
        out = out / "silent"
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
    movie = out / f"{project['project_id']}.mp4"
    if args.command == "verify":
        report = check_video(movie, size, total, True, audio)
    else:
        render(folder, out, docs, timeline, size, compose_only=args.command == "compose")
        if (out / "subtitles.srt").read_text(encoding="utf-8") != timing.srt(timeline):
            raise ValueError("SRT 与时间轴不一致，请重新生成字幕")
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            target = Path(tmp) / movie.name
            compose(out, timeline, audio, size, target, project["style"])
            report = check_video(target, size, total, True, audio)
            target.replace(movie)
    report.update(file=movie.name, scenes=len(timeline["scenes"]), timeline_ms=total,
                  captions=sum(len(shot["captions"]) for _, _, shot in timing.shots(timeline)))
    save_json(out / "verify.json", report)
    print(f"全片解码及规格检查通过 · {movie}\n{report}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, description in [
        ("doctor", "检查工具、默认语音和编码器"), ("voice", "配音、测时、生成时间轴与 SRT"),
        ("render", "渲染画面，可用 --scene 指定一幕"), ("subtitles", "从制作时间轴重新导出字幕"),
        ("compose", "复用各幕画面合成并验证"), ("verify", "核对规格并完整解码"),
        ("build", "从场景源码和工程文件开始全量制作")
    ]:
        p = commands.add_parser(name, help=description)
        if name != "doctor":
            p.add_argument("folder", type=Path)
            p.add_argument("--preview", action="store_true", help="短边最多 720 px，30 fps")
            p.add_argument("--silent", action="store_true", help="使用源时间轴，保留字幕、跳过配音，输出到独立的 silent/ 目录")
        if name in ("build", "voice", "doctor"):
            p.add_argument("--voice", default="Tingting")
        if name in ("build", "voice"):
            p.add_argument("--rate", type=int, help="覆盖各幕 parameters.say_rate，均未设置时跟随系统")
            p.add_argument("--model", type=Path, help="可选 Piper ONNX 模型，旁边需有 .onnx.json")
            p.add_argument("--length-scale", type=float, default=1.0, help="Piper 全片发音时长系数")
        if name == "render":
            p.add_argument("--scene")
    args = parser.parse_args()
    if args.command in ("build", "voice"):
        if args.model and (args.rate is not None or args.silent):
            parser.error("--model 不能与 --rate 或 --silent 一起使用")
        if not 0 < args.length_scale < float("inf") or (not args.model and args.length_scale != 1.0):
            parser.error("--length-scale 仅适用于 Piper 模型，须为有限正数")
    try:
        execute(args)
    except (OSError, ValueError, wave.Error) as exc:
        parser.exit(1, f"制作失败：{exc}\n")


if __name__ == "__main__":
    main()

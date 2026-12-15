"""从本课目录调用统一制作工具，保留 Piper 模型选项。"""
import argparse
import subprocess
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
ROOT = PROJECT.parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sound = parser.add_mutually_exclusive_group()
    sound.add_argument("--model", type=Path, help="华妍 ONNX 模型，默认使用系统语音")
    sound.add_argument("--silent", action="store_true", help="保留字幕，生成无音轨视频")
    parser.add_argument("--preview", action="store_true", help="生成 720p30 预览")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--audio-only", action="store_true", help="仅生成配音、时间轴与字幕")
    mode.add_argument("--encode-only", action="store_true", help="复用有效的分幕视频合成")
    args = parser.parse_args()
    if args.audio_only and args.silent:
        parser.error("--audio-only 不能与 --silent 一起使用")
    if args.encode_only and args.model:
        parser.error("切换语音模型需重新测时，请去掉 --encode-only")
    command = "voice" if args.audio_only else "compose" if args.encode_only else "build"
    run = ["uv", "run"]
    if args.model:
        run.extend(["--with", "piper-tts==1.9.1"])
    run.extend(["scripts/video_build.py", command, str(PROJECT)])
    if args.model:
        run.extend(["--model", str(args.model.resolve()), "--length-scale", "0.89"])
    if args.preview:
        run.append("--preview")
    if args.silent:
        run.append("--silent")
    return subprocess.call(run, cwd=ROOT)


if __name__ == "__main__":
    raise SystemExit(main())

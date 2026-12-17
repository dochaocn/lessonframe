# /// script
# requires-python = ">=3.11"
# dependencies = ["jsonschema==4.26.0", "ffmpeg-binaries==1.1.0"]
# ///
"""检索、校验或重新渲染组件图鉴。"""

import argparse
import ast
import os
import re
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts/component_samples.py"
IMAGES = ROOT / "docs/components"
SIZE = (576, 324)


def names():
    # ManimGX 安装在独立工具环境，读取样例键即可，无需在此导入渲染器。
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    table = next(
        node.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id == "SAMPLES"
    )
    keys = [ast.literal_eval(key) for key in table.keys]
    if len(keys) != len(set(keys)) or not all(re.fullmatch("[a-z][a-z_0-9]*", key) for key in keys):
        raise ValueError("样例名重复或无效")
    return keys


def check():
    catalog = (ROOT / "COMPONENTS.md").read_text(encoding="utf-8")
    used = re.findall(r"!\[.*?\]\(docs/components/(\w+)\.png\)", catalog)
    if sorted(used) != sorted(names()):
        raise ValueError("请逐一登记图例，检查样例名和重复项")
    for link in re.findall(r"\]\(([^)]+)\)", catalog):
        path = link.split("#")[0]
        if path and "://" not in path and not (ROOT / path).exists():
            raise ValueError(f"目录链接失效 {link}")
    for name in used:
        validate(IMAGES / f"{name}.png")


def validate(path):
    with path.open("rb") as source:
        header = source.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n" or header[16:24] != b"".join(
        n.to_bytes(4, "big") for n in SIZE
    ):
        raise ValueError(f"图例格式或尺寸无效 {path}")


def render(keys):
    if __package__:
        from . import video_build as build
    else:
        import video_build as build

    IMAGES.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=IMAGES) as tmp:
        for key in keys:
            env = dict(
                os.environ,
                PYTHONPATH=str(ROOT),
                PYTHONDONTWRITEBYTECODE="1",
                VIDEO_STYLE="light" if key == "strip" else "dark",
                SAMPLE_NAME=key,
            )
            clip = Path(tmp) / "sample.mp4"
            image = Path(tmp) / f"{key}.png"
            build.run(
                [
                    build.binary("manimgx"),
                    "render",
                    SOURCE,
                    "-o",
                    clip,
                    "-r",
                    "1152x648",
                    "--fps",
                    "1",
                    "--crf",
                    "1",
                ],
                env=env,
            )
            build.ff(
                "-i", clip, "-frames:v", "1", "-vf", f"scale={SIZE[0]}:{SIZE[1]}:flags=lanczos", image
            )
            validate(image)
            clip.unlink()
        for key in keys:
            (Path(tmp) / f"{key}.png").replace(IMAGES / f"{key}.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--find", metavar="关键词", help="在组件图鉴中检索名称和用法")
    mode.add_argument("--write", action="store_true", help="重新渲染图例，默认只读检查")
    parser.add_argument("--only", action="append", help="仅重绘指定图例，可重复")
    args = parser.parse_args()
    if args.only and not args.write:
        parser.error("--only 需配合 --write")
    if args.find is not None:
        word = args.find.casefold()
        for line in (ROOT / "COMPONENTS.md").read_text(encoding="utf-8").splitlines():
            if "](#" not in line and word in line.casefold():
                print(line)
        raise SystemExit(0)
    if args.write:
        keys = names()
        for key in args.only or ():
            if key not in keys:
                parser.error(f"未知图例 {key}，可选值为 {', '.join(keys)}")
        render(list(dict.fromkeys(args.only or keys)))
    check()
    print(f"图鉴检查通过 · {len(names())} 张图例")

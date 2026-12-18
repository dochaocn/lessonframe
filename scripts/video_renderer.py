"""原生 Python 场景与独立封面的 ManimGX 命令行适配器。"""
import ast
import json
import os
from dataclasses import dataclass
from pathlib import Path

from scripts.video_tools import binary, digest, run
from styles.art import LOCAL, art_style

NAME = "manimgx"


def check_renderer(project, scene):
    name = scene.get("renderer", project["renderer"])
    if name != NAME:
        raise ValueError(f"{scene['id']} 未知渲染引擎 {name!r}，请使用 {NAME}")


@dataclass(frozen=True)
class SceneRequest:
    root: Path
    folder: Path
    scene_ids: frozenset[str]
    scene: dict
    track: dict
    timeline_path: Path
    size: tuple[int, int, float]
    style: str
    art_style: str = LOCAL

    @property
    def scene_id(self) -> str:
        return self.scene["id"]

    @property
    def parameters(self) -> dict:
        return self.scene.get("parameters", {})


def doctor() -> str:
    exe = binary("manimgx")
    version = run([exe, "--version"]).decode().splitlines()[0]
    return f"{version} · {exe}"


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


def source(request: SceneRequest) -> Path:
    return request.folder / "scenes" / f"{request.scene_id}.py"


def dependencies(request: SceneRequest) -> tuple:
    src = source(request)
    if not src.is_file():
        raise ValueError(f"缺少场景源码 {src}，请按分镜编写后再渲染")
    shared = {p.name: digest(p.read_text(encoding="utf-8"))
              for p in src.parent.glob("*.py") if p.stem not in request.scene_ids}
    try:
        library = library_sources([src, *(src.parent / name for name in shared)], request.root)
    except SyntaxError as exc:
        raise ValueError(f"{request.scene_id} 源码语法错误 {exc.filename}:{exc.lineno} {exc.msg}") from exc
    # 沿用已有片段的依赖顺序和文本编码。
    return shared, src.read_text(encoding="utf-8"), library


def environment(root, style, selected_style=LOCAL, **variables):
    env = dict(os.environ, VIDEO_STYLE=style, VIDEO_ART_STYLE=selected_style,
               PYTHONDONTWRITEBYTECODE="1", **variables)
    env["PYTHONPATH"] = os.pathsep.join(filter(None, [str(root), env.get("PYTHONPATH")]))
    return env


def render(request: SceneRequest, target: Path) -> list[dict]:
    w, h, fps = request.size
    checks = target.parent / "checks.jsonl"
    env = environment(request.root, request.style, request.art_style,
                      VIDEO_TIMELINE=str(request.timeline_path),
                      VIDEO_CHECKS=str(checks), VIDEO_SCENE=request.scene_id,
                      VIDEO_PARAMETERS=json.dumps(request.parameters))
    run([binary("manimgx"), "render", source(request), "-o", target, "-r", f"{w}x{h}",
         "--fps", str(round(fps)), "--preset", "veryfast", "--crf", "17"], env=env)
    if not checks.exists():
        return []
    return [json.loads(line) for line in checks.read_text(encoding="utf-8").splitlines()]


def render_cover_clip(root, folder, project, width, height, clip):
    scene = folder / "cover.py"
    if not scene.is_file():
        scene = root / "components/cover.py"
    env = environment(root, project["style"], art_style(project), VIDEO_PROJECT=str(folder / "project.json"))
    run([binary("manimgx"), "render", scene, "-o", clip, "-r", f"{width}x{height}",
         "--fps", "1", "--crf", "1"], env=env)

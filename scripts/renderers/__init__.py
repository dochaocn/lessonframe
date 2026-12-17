"""注册内置适配器。导入时不探测外部工具，也不执行工程指定的模块。"""
from . import manimgx
from .base import Renderer, SceneRequest

__all__ = ["ENGINES", "LEGACY_RENDERER", "Renderer", "SceneRequest", "doctor", "resolve"]

# V0.4 及以前的片段记录没有引擎字段。
LEGACY_RENDERER = "manimgx"
ENGINES: dict[str, Renderer] = {"manimgx": manimgx}


def doctor(name: str = "manimgx") -> str:
    """默认检查原有制作环境，其他引擎仅按需检查。"""
    return f"{name} · {ENGINES[name].doctor()}"


def resolve(project, scene) -> tuple[str, Renderer]:
    name = scene.get("renderer", project["renderer"])
    if name not in ENGINES:
        raise ValueError(f"{scene['id']} 未知渲染引擎 {name!r}，可用引擎：{', '.join(ENGINES)}")
    return name, ENGINES[name]

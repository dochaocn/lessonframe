"""分幕渲染接口。声音、全片字幕和转场由制作主控统一处理。"""
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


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

    @property
    def scene_id(self) -> str:
        return self.scene["id"]

    @property
    def parameters(self) -> dict:
        return self.scene.get("parameters", {})


class Renderer(Protocol):
    def doctor(self) -> str:
        """检查本机环境，返回版本和可执行文件位置。"""
        ...

    def dependencies(self, request: SceneRequest) -> tuple:
        """检查源码，返回参与片段签名的可 JSON 编码数据。合成时也会调用。"""
        ...

    def render(self, request: SceneRequest, target: Path) -> list[dict]:
        """写入单幕无声 MP4，返回本幕质量检查点。"""
        ...

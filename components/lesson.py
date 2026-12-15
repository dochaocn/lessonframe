"""使用镜头内毫秒安排串行动作，同一动作可同时播放多个动画。"""
import json
import os
from pathlib import Path


def shots():
    timeline = json.loads(Path(os.environ["VIDEO_TIMELINE"]).read_text(encoding="utf-8"))
    scene = next(s for s in timeline["scenes"] if s["scene_id"] == os.environ["VIDEO_SCENE"])
    return {shot["shot_id"]: shot for shot in scene["shots"]}


class Shot:
    def __init__(self, scene, track):
        self.scene = scene
        self.track = track
        self.actions = {a["action_id"]: a for a in track["actions"]}
        self.elapsed = 0

    def _until(self, end):
        if end < self.elapsed:
            raise ValueError(f"{self.track['shot_id']} 动作重叠，请将并行动画放在同一 play 中")
        if end > self.elapsed:
            self.scene.wait((end - self.elapsed) / 1000)
        self.elapsed = end

    def play(self, action_id, *animations):
        event = self.actions.pop(action_id)
        self._until(event["start_ms"])
        self.scene.play(*animations, run_time=event["duration_ms"] / 1000)
        self.elapsed += event["duration_ms"]

    def finish(self):
        if self.actions:
            raise ValueError(f"{self.track['shot_id']} 还有未播放动作 {list(self.actions)}")
        self._until(self.track["duration_ms"])


def hold_question(scene, pause):
    """读题结束后保留已有题面。拒绝在独立思考期间插入提示。"""
    if any(pause[k] for k in ("actions", "speech", "captions")):
        raise ValueError(f"{pause['shot_id']} 思考镜头应为三轨留空")
    scene.wait(pause["duration_ms"] / 1000)

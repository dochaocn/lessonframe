"""连续镜头的动作进度。在同一帧里，可按不同动作 ID 同时驱动多个对象。"""

from components.lesson import shots


class Motion:
    def __init__(self, shot_id):
        track = shots()[shot_id]
        self.seconds = track["duration_ms"] / 1000
        self.events = {
            event["action_id"]: (event["start_ms"] / 1000, event["duration_ms"] / 1000)
            for event in track["actions"]
        }

    def phase(self, action_id, seconds):
        start, duration = self.events[action_id]
        return max(0.0, min(1.0, (seconds - start) / duration))


def smooth(x):
    """五次平滑插值，端点的速度、加速度均为零。"""
    u = max(0, min(1, x))
    return u**3 * (10 - 15 * u + 6 * u * u)

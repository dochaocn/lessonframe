"""固定机位的逐镜观察提示。每镜由 cue 和 show 两个串行动作驱动。"""

import manimgx as m
from components.lesson import Shot, shots
from components.quality import check_caption, check_text
from components.classroom import watermark


def guided_steps(scene, heading, backdrop, cues, animations, narration):
    """传入已排版的标题、背景、逐镜提示及动画工厂。每镜对应一句旁白。"""
    scene.add(backdrop, watermark(), heading)
    previous = None
    timeline = shots()
    for track, cue, make, sentence in zip(
        timeline.values(), cues, animations, narration, strict=True
    ):
        player = Shot(scene, track)
        if previous is not None:
            scene.remove(previous)
        player.play("cue", m.FadeIn(cue))
        player.play("show", *make())
        player.finish()
        t = track["duration_ms"] // 2
        check_text(track, t, heading, "标题", zone="title")
        check_text(track, t, cue, "观察提示")
        for caption in track["captions"]:
            if not sentence.startswith(caption["text"]):
                raise ValueError("字幕与分镜不一致")
            sentence = sentence[len(caption["text"]) :]
            check_caption(
                track,
                caption["start_ms"] + caption["duration_ms"] // 2,
                caption["text"],
            )
        if sentence:
            raise ValueError("字幕不完整")
        previous = cue

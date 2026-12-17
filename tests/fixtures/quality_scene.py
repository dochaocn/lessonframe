"""质量检查用的两幕静态测试卡。"""
import json
import os

import manimgx as m

from components.classroom import reading, text, watermark
from components.lesson import shots
from components.quality import check_caption, check_reading, check_text


class QualityCard(m.Scene):
    def construct(self):
        params = json.loads(os.environ["VIDEO_PARAMETERS"])
        shot = next(iter(shots().values()))
        self.add(watermark())
        if shot["shot_id"] == "question":
            self.add(text("测力计的示数是多少？"))
        else:
            label = text("测力计示数").move_to([params["x"] * m.config.frame_width, 1, 0])
            display = reading(params["display_n"], "N").shift(.35 * m.DOWN)
            self.add(label, display)
            check_text(shot, 400, label, "测力计示数")
            check_reading(shot, 400, display[0], "force_n")
            check_caption(shot, 400, "示数是 4 牛。")
        self.wait(shot["duration_ms"] / 1000)

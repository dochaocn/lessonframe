"""在镜头的稳定状态记录实际对象。由制作工具把镜头时间换算到对应成片。"""
import json
import os

import manimgx as m


def _record(shot, at_ms, **data):
    path = os.getenv("VIDEO_CHECKS")
    if not path:
        return
    if type(at_ms) is not int or not 0 <= at_ms < shot["duration_ms"]:
        raise ValueError(f"{shot['shot_id']} 检查点 {at_ms} ms 超出镜头")
    with open(path, "a", encoding="utf-8") as out:
        print(json.dumps(dict(shot_id=shot["shot_id"], at_ms=at_ms, **data),
                         ensure_ascii=False, allow_nan=False), file=out)


def check_text(shot, at_ms, obj, label, zone="demo"):
    """固定正视相机。记录已排版对象的左、上、右、下边界，占画幅的比例。"""
    if zone not in ("title", "demo", "captions"):
        raise ValueError(f"未知文字区域 {zone}")
    w, h = m.config.frame_width, m.config.frame_height
    bounds = [.5 + obj.get_left()[0] / w, .5 - obj.get_top()[1] / h,
              .5 + obj.get_right()[0] / w, .5 - obj.get_bottom()[1] / h]
    _record(shot, at_ms, kind="text_bounds", label=label, zone=zone, bounds=list(map(float, bounds)))


def check_reading(shot, at_ms, number, parameter):
    """number 为 DecimalNumber，例如 reading(...) 返回组的第 0 项。"""
    _record(shot, at_ms, kind="reading", parameter=parameter,
            value=float(number.get_value()), decimals=number.num_decimal_places)


def check_caption(shot, at_ms, text):
    """在关键动作处检查应出现的字幕。传 None 表示此时应留白。"""
    _record(shot, at_ms, kind="caption_sync", expected=text)

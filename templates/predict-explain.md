# 教学模板 · 先预测，再用证据解释

适用于学生能根据已有信息先作判断、再通过操作或推导验证的课。先写一句可判定的任务，例如“给出两次拉力读数，能用竖直方向的平衡关系求浮力”。把能区分猜对和理解的理由写入 `brief.md`。

## 替换内容

| 阶段 | 写入分镜和时间轴 | 横屏分数课 | 竖屏浮力课 |
| --- | --- | --- | --- |
| 给出条件 | 第一幕固定参照，展示必要数据 | `divide` 等大的纸带 | `measure` 空气中和水中示数 |
| 提问 | 最后一个动作 `question` 换标题，随后读题 | 哪块更大？为什么？ | 浮力有多大？ |
| 独立思考（按需） | 需要时单列 `think`，三轨留空，保持题面 | 7–12 秒 | 11–16 秒 |
| 验证 | 第二幕先展示比较依据 | `compare/overlay` 等比例叠放 | `balance/forces` 同尺画三力 |
| 解释 | 把结论同依据放在一起 | `reveal` 斜线与不等式 | `relation` 平衡式，`result` 代入求值 |

## 复用方式

从 [工程模板](video-project/) 初始化新课，按上表替换题目、数据、镜头和轨道。已有工程保留原 ID。以下代码用于一幕含演示和独立思考两个镜头的场景，动作 ID 和镜头 ID 以新课为准。

```python
import manimgx as m
from components.classroom import ask_and_hold, text, title
from components.lesson import Shot, shots

class Predict(m.Scene):
    def construct(self):
        tracks = shots()
        demo = Shot(self, tracks["observe"])
        heading = title("观察两次读数")
        self.add(heading)
        demo.play("show", m.FadeIn(text("第一次  6 N     第二次  4 N")))
        ask_and_hold(demo, heading, "两次读数相差多少？", tracks["think"])
```

第一镜的时间轴安排 `show` 和 `question` 两个动作，题面出现之后再读题。按[问答节奏](../.agents/skills/science-video-creator/references/teaching-design.md#问答节奏)决定停顿。上例只需一步减法，若同幕揭晓，可像下面这样短停。若紧接 1.3 秒幕间转场，通常已有足够间隔，可省去 `think`，改用 `demo.play` 展示题面并调用 `demo.finish()`。

```json
{"shot_id":"think","duration_ms":600,"actions":[],"speech":[],"captions":[]}
```

同幕揭晓时直接接验证镜头。若另起一幕，先重新画出必要条件。按动作 ID 播放验证与结论，最后调用 `shot.finish()` 补齐停留。两种完整实现见 [纸带叠放](../projects/fractions/scenes/scene_02.py) 和 [力的平衡](../projects/buoyancy-scale/scenes/scene_02.py)。

交付前按播放时间核对提问到揭晓的总间隔。独立思考时检查读题结束、思考中点、最后一帧、揭晓起点。不能提前出现答案颜色、大小符号、结论字幕或解说。若修改了题目，回查两幕中的数据、学生任务和判断依据。

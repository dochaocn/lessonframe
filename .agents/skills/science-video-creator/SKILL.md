---
name: science-video-creator
description: 在 manimgx 工作空间设计、制作、修改和审阅教学视频。适用于科普动画、讲题、实验、算法演示与人文课程的分镜、解说、配音、字幕、ManimGX 渲染与 MP4 交付，也适用于“只改第三幕”等续作请求。单纯问知识点、维护工具或整理产物时无需启动。
---

# 教学视频制作

将需求落实为可继续编辑的课程工程。用户只要方案、审阅或某个步骤时按指定范围交付。用户要求制作视频时，继续编写动画源码、渲染、检查和交付可播放成片。

## 选定工程

工作空间根目录含 `scripts/video_project.py`、`templates/video-project/` 和 `schemas/`。本 Skill 在根目录下的 `.agents/skills/science-video-creator/`，以下命令均在根目录执行。按 [工程协议](../../../docs/video-project.md) 读写文件。

- 新课从需求提取主题、受众、目标、语言、时长、画幅以及用户指定的演示、旁白和练习。缺少非关键选项时作合理选择并记入 `brief.md`。不要把模板样例当作用户要求。
- 新建时取未占用的小写英文短名，运行 `uv run scripts/video_project.py init <项目名>`。先确认目标目录不存在。替换三份 JSON 和 `brief.md`、`knowledge.md`、`review.md` 的示例内容。保留版本、项目 ID 和相对 Schema 路径。
- 续作时先读目标工程。通过用户给出的名称、路径或对话定位它。多个候选无法区分时再问。已有项目不重复初始化。只读审阅不改文件，直接指出问题所在镜头、时间、影响和修复建议。

## 从一句需求到可审阅方案

1. 按 [教学设计规范](references/teaching-design.md) 写 `project.json` 和 `brief.md`。保存原始需求，区分用户要求和补充假设。用一张小表串起学习目标、支撑镜头、学生任务和判断依据。每个结论在 `knowledge.md` 留下推导、可复核输入或可靠出处。记录必要前提和易错点。
2. 按 [动画视觉规范](references/visual-design.md) 写 `storyboard.json`。先扣除用户指定的观察或思考时间，再分配各幕预算。每幕有具体目标，每镜写清固定参照、动作对象、路径和结果。对需要读出的句子逐段编写自然旁白，单独标识动作和旁白。保留稳定 ID，课程专用数据放入幕的 `parameters`。
3. 在 `timeline.json` 按分镜顺序排定各轨。使用镜头内相对毫秒，初稿为 `estimated`。每个动作和每句旁白均恰好排一次。字幕可按语义拆句并关联 `narration_id`。无声课将 `narration` 和 `speech` 设为空数组，必要信息通过画面或独立字幕传达。没有实际音频时不编造配音路径和实测时长。
4. 需要答题时，先让学生读完题目。将规定停顿单列为镜头，保持题干可见，不提前用旁白、字幕、符号或配色泄露答案。随后演示判断依据。先交代结果还是先展示证据，按课程目标决定。

## 局部修改

按幕、镜头、动作或旁白 ID 确定影响范围。纯画面变化优先只改对应分镜。更改解说时联动字幕、动作锚点和时间预算。旧音频若已失效，保留原文件，清除失效引用并将待重新测时的方案标为估算。保留无关内容和用户指定的总时长、停顿及画幅。无法同时满足的硬约束要明确指出，不能靠放宽容差通过校验。

## 校验制作方案

在写入工程后执行以下命令。遇到校验错误要修改源数据并重试。两份 Markdown 审阅稿由工具生成，不要直接改写。

```sh
uv run scripts/video_project.py check projects/<项目名>
uv run scripts/video_project.py export projects/<项目名>
```

读回 `storyboard.md` 和 `narration.md`，逐项对照原始需求。复核数字、引用、答案、停顿、字幕与动作配合，检查是否残留模板内容。按镜头和语句分别计数。工程校验通过仍可能出现单句超时。有旁白时按段试读，优先精简超时语句，不能用全片语音总时长代替逐段核查。试读用时不等于正式录音时间轴。

把实际检查结果、假设与待验证项写入 `review.md`，不要预先勾选未执行的试听或渲染检查。

## 独立封面

默认随成片交付一张独立 PNG，不给视频增加片头。新课优先在工程根目录编写 `cover.py`，复用本课主题和一个有辨识度的图形。封面文字只显示课程标题，按语义断行，省略“数学”“物理”等学科标签，避免提前透露练习答案。没有专用源码时使用通用封面。参见[制作独立封面](../../../docs/production.md#制作独立封面)。

`build` 自动生成封面。只补图或改图时用 `uv run scripts/video_build.py cover projects/<项目名>`，预览加 `--preview`，无需声音参数。检查 `previews/cover.png` 和 `output/cover.png` 的原图及缩略图，交付时链接正式封面。用户要求跳过时给 `build` 加 `--no-cover`。

## 渲染与交付

只需方案时链接分镜稿、解说词和工程目录，标明估算或实测。制作成片时阅读[本地制作说明](../../../docs/production.md)，使用 `uv run scripts/video_build.py` 执行下列子命令。全部从工作空间根目录运行。

旁白和背景音乐独立控制，保留已有字幕。下列命令除 `doctor` 外保持同一组声音参数，预览再加 `--preview`。默认按分镜配音、不加音乐。只要音乐用 `--no-narration --music`，旁白加音乐用 `--music`。无声版用 `--silent`，检查成片没有音轨。关闭旁白时从 `previews/silent/` 或 `output/silent/` 读取源时间轴对应的制作文件。用户要求配音但临时缺配音时，仍按第 3 步交付无配音预览。

配乐使用根目录 `music/` 下唯一的本地音频。未提供时说明缺口，不擅自选曲。音乐版成片、字幕和检查报告在 `previews/` 或 `output/` 的 `music-only/`（只有音乐）或 `narration-music/`（含旁白）下。只换曲或调音量时复用对应的分幕画面，执行 `compose`，按需加 `--music-volume`。保留原曲的音量变化，不额外添加淡入淡出。试听首尾、循环接缝和旁白清晰度，详见[声音组合](../../../docs/production.md#组合旁白和背景音乐)。

1. 用 `doctor` 检查本机工具。用 `voice projects/<项目名>` 测时，读取 `output/timeline.json`。保留工程根目录的原预算。超时先精简解说，再复核动作与旁白。已有录音优先，无声课程跳过语音合成。
2. 由 Codex 为每幕编写 `scenes/<幕 ID>.py`，每个文件一个 ManimGX 场景。按环境变量 `VIDEO_TIMELINE`、`VIDEO_SCENE` 读取本幕制作时间，画面包含教学标注，配音与字幕留给合成。先查[公共组件与主题](../../../docs/components.md)，需要独立思考时可复用[预测与解释模板](../../../templates/predict-explain.md)。参考[横屏分数课](../../../projects/fractions/scenes/)和[竖屏浮力课](../../../projects/buoyancy-scale/scenes/)。命令行只执行已经写好的场景。
3. 运行 `build projects/<项目名> --preview`。检查预览片的实际字幕、配音、关键帧、停顿和接缝。修改 JSON 后重新测时。若语音服务不可用且没有录音，使用 `--preview --silent` 输出明确标注的无配音预览，并说明缺口。
4. 运行 `build projects/<项目名>` 制作正式视频。局部续作时，若已有其他有效片段，用 `render projects/<项目名> --scene <幕 ID>` 重渲染目标幕，再运行 `compose projects/<项目名>`。复用前核对公共素材是否改变。
5. 检查本轮退出状态和 `verify.json`，回看实际成片并更新 `review.md`。按实际完成范围交付 MP4、字幕、工程和检查结果。发生错误后先修复再重试，不把上轮的同名文件当作新结果。

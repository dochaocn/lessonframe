---
name: science-video-creator
description: 在 manimgx 工作空间设计、制作、修改和审阅教学视频。适用于科普动画、讲题、实验、算法演示与人文课程的分镜、解说、配音、字幕、ManimGX 渲染与 MP4 交付，也适用于“只改第三幕”等续作请求。单纯问知识点、维护工具或整理产物时无需启动。
---

# 教学视频制作

将需求落实为可继续编辑的课程工程。用户只要方案、审阅或某个步骤时按指定范围交付。用户要求制作视频时，继续编写动画源码、渲染、检查和交付可播放成片。

遵循[本地程序优先、AI 按需介入](../../../AGENTS.md#长期架构原则)。用本地工具检索组件、统计镜头和语句、计算时间、核对数据和生成媒体。由 AI 判断教学表达、证据是否充分及如何修复问题。局部续作先定位变更和依赖，复用仍有效的片段。

## 选定工程

工作空间根目录含 `scripts/video_project.py`、`templates/video-project/` 和 `schemas/`。本 Skill 在根目录下的 `.agents/skills/science-video-creator/`，以下命令均在根目录执行。按 [工程协议](../../../docs/video-project.md) 读写文件。

- 新课从需求提取主题、受众、目标、语言、时长、画幅以及用户指定的演示、旁白和练习。缺少非关键选项时作合理选择并记入 `brief.md`。不要把模板样例当作用户要求。
- 新建时取未占用的小写英文短名，运行 `uv run scripts/video_project.py init <项目名>`。先确认目标目录不存在。替换三份 JSON 和 `brief.md`、`knowledge.md`、`review.md` 的示例内容。保留版本、项目 ID 和相对 Schema 路径。
- 续作先用 `uv run scripts/video_project.py check projects/<项目名> --summary` 查看源稿的全片统计、时间口径和组件提示。通过用户给出的名称、路径或对话定位它。多个候选无法区分时再问。已有项目不重复初始化。只读审阅不改文件，直接指出问题所在镜头、时间、影响和修复建议。

## 先查组件，再设计画面

新课、续集、改镜头和定制封面都先查[可视化组件目录](../../../COMPONENTS.md)和[候选目录](../../../CANDIDATES.md)。运行 `uv run scripts/component_reuse.py --find 关键词` 检索图鉴、登记和系列选题，系列课另按选题 ID 检索。必要时换用同义词，查看候选源码、可用图例和课程实例。核对画幅、主题、比例、坐标锚点、返回值和模型适用范围。旧课只核对已有公共组件时可加 `--catalog-only` 跳过选题与评分。未命中或需要评估候选时恢复完整检索。

1. 优先直接导入已有组件。能调参数、组合图层或在本课加少量布局代码时，保留公共实现。用静态绝对导入，如 `from components.astronomy import earth, satellite`，不要复制函数、从其他课程导入或把图例 PNG 当作动画对象。
2. 在分镜已有的 `shots[].assets` 中按需记录选用的完整名称，如 `components.astronomy.earth`。课程专用数据放在幕的 `parameters`。只交付方案时写明计划使用的组件，不声称已渲染。局部修改保留无关镜头和关联 ID。
3. 命中候选且另一门课确有需要时，在相关镜头的 `assets` 追加 `candidate:<登记ID>`。处理工程 `check` 或 `export` 的复核提示。同一课多个镜头只算一次。跨课申请先按[评分与复核规则](../../../docs/component-reuse.md)重评，未提取时在 `reviewed` 按申请工程写明结论。只读审阅或只做方案时说明待办，不超范围改库或渲染。
4. 未找到公共实现时核对同类课源码。按独立性、通用性、参数化、制作成本各给 0–2 分，记录理由和确认适用的选题 ID 至 [reuse.json](../../../components/reuse.json)。工具根据未成片选题计算未来需求 0–2 分。7–10 分提取到公共库并更新来源及分镜引用，4–6 分留在原课并登记候选，0–3 分保留本课，仍可能复用或有人申请的也要登记。
5. 新增公共实现时保留旧画面并补充测试、[渲染样例](../../../scripts/component_samples.py)和图鉴条目，按目录维护说明重绘查图。登记、申请或关联选题状态变化后运行 `uv run scripts/component_reuse.py --write`，处理待办，交付制作结果前用不带 `--write` 的命令复查。不要为解决其他工程的历史待办扩大本次制作范围。
6. 改共享组件要追踪受影响的场景和封面，复查旧实例与新画面。将实际复用、扩展或新增的组件及核对结果简记在本课 `review.md`。不要为登记组件而批量改写历史分镜。

## 从一句需求到可审阅方案

1. 按 [教学设计规范](references/teaching-design.md) 写 `project.json` 和 `brief.md`。保存原始需求，区分用户要求和补充假设。用一张小表串起学习目标、支撑镜头、学生任务和判断依据。每个结论在 `knowledge.md` 留下推导、可复核输入或可靠出处。记录必要前提和易错点。
2. 按 [动画视觉规范](references/visual-design.md) 写 `storyboard.json`。新课默认用 `video.duration_basis: playback`，先从播放目标扣除每处 1300 ms 的幕间转场，再预留观察或思考时间，最后分配其余正文预算。旧工程缺省按正文校验，复验旧片与按当前规则重制的时长可能不同。每幕有具体目标，每镜写清固定参照、动作对象、路径和结果。对需要读出的句子逐段编写自然旁白，单独标识动作和旁白。保留稳定 ID，课程专用数据放入幕的 `parameters`。
3. 在 `timeline.json` 按分镜顺序排定各轨。使用镜头内相对毫秒，初稿为 `estimated`。每个动作和每句旁白均恰好排一次。字幕可按语义拆句并关联 `narration_id`。无声课将 `narration` 和 `speech` 设为空数组，必要信息通过画面或独立字幕传达。没有实际音频时不编造配音路径和实测时长。
4. 需要答题时，先让学生读完题目。将规定停顿单列为镜头，保持题干可见，不提前用旁白、字幕、符号或配色泄露答案。随后演示判断依据。先交代结果还是先展示证据，按课程目标决定。

## 局部修改

在 `check` 命令后加 `--id scene_02`、`--id scene_02/compare` 或 `--id scene_02/compare/explain`，按幕、镜头、动作或旁白定位。动作与旁白重名时在末级 ID 前加 `action/` 或 `narration/`。摘要中的播放位置按源时间轴计算，审片以对应成片报告为准。纯画面变化优先只改对应分镜。更改解说时联动字幕、动作锚点和时间预算。旧音频若已失效，保留原文件，清除失效引用并将待重新测时的方案标为估算。保留无关内容和用户指定的总时长、停顿及画幅。无法同时满足的硬约束要明确指出，不能靠放宽容差通过校验。

## 校验制作方案

在写入工程后执行以下命令。遇到校验错误要修改源数据并重试。两份 Markdown 审阅稿由工具生成，不要直接改写。

```sh
uv run scripts/video_project.py check projects/<项目名> --summary
uv run scripts/video_project.py export projects/<项目名>
```

读回 `storyboard.md` 和 `narration.md`，逐项对照原始需求。复核数字、引用、答案、停顿、字幕与动作配合，检查是否残留模板内容。镜头和语句数取自摘要的 `counts.shots` 和 `counts.narration`。核查关键数据时仍要独立复算。工程校验通过仍可能出现单句超时。有旁白时按段试读，优先精简超时语句，不能用全片语音总时长代替逐段核查。试读用时不等于正式录音时间轴。

把实际检查结果、假设与待验证项写入 `review.md`，不要预先勾选未执行的试听或渲染检查。

## 独立封面

按[独立封面出图标准](references/visual-design.md#6-独立封面出图标准)和[本地制作说明](../../../docs/production.md#制作独立封面)执行。每集只交付 3:4 和 4:3 两张 PNG，标题和文件名使用完整片名，保留标点。

1. 新制或重做默认编写工程 `cover.py`，用 Python + ManimGX 分别绘制两种画幅的主体和标题。缺少定制源码时脚本可用通用场景。只做封面用 `uv run scripts/video_build.py cover projects/<项目名>`。先加 `--preview` 检查，正式制作去掉该参数。
2. 只有用户表示不满意或明确要求大模型直接出图时，才用生图工具分别制作无字底图，按制作说明保存到 `assets/cover/`，准备片名断行文件。预览和正式命令都加 `--cover-source ai`。脚本只排字和导出，不调用生图模型。不能因存在旧插画或渲染失败自行切换。
3. `build` 默认保留已有双版定稿，新工程默认用 ManimGX。需要随正片重画时明确加 `--cover-source manimgx`，要求跳过封面时加 `--no-cover`。只要求预览时止于 `previews/`。检查两版原图和缩略图，记录制作方式与检查结果，分别链接 `output/3x4/<片名>.png` 和 `output/4x3/<片名>.png`。

## 渲染与交付

只需方案时链接分镜稿、解说词和工程目录，标明估算或实测。制作成片时阅读[本地制作说明](../../../docs/production.md)，使用 `uv run scripts/video_build.py` 执行下列子命令。全部从工作空间根目录运行。

旁白和背景音乐独立控制，保留已有字幕。下列命令除 `doctor` 外保持同一组声音参数，预览再加 `--preview`。默认按分镜配音、不加音乐。只要音乐用 `--no-narration --music`，旁白加音乐用 `--music`。无声版用 `--silent`，检查成片没有音轨。关闭旁白时从 `previews/silent/` 或 `output/silent/` 读取源时间轴对应的制作文件。用户要求配音但临时缺配音时，仍按第 3 步交付无配音预览。

配乐使用根目录 `music/` 下唯一的本地音频。未提供时说明缺口，不擅自选曲。音乐版成片、字幕和检查报告在 `previews/` 或 `output/` 的 `music-only/`（只有音乐）或 `narration-music/`（含旁白）下。只换曲或调音量时复用对应的分幕画面，执行 `compose`，按需加 `--music-volume`。保留原曲的音量变化，不额外添加淡入淡出。试听首尾、循环接缝和旁白清晰度，详见[声音组合](../../../docs/production.md#组合旁白和背景音乐)。

1. 用 `doctor` 检查本机工具。用 `voice projects/<项目名> --summary` 测时，先查 `speech.overruns` 和缓存数量。按 ID 查看日志和 `output/timeline.json` 中对应的实际起点、时长及相邻事件。保留工程根目录的原预算。超时先精简解说，再复核动作与旁白。已有录音优先，无声课程跳过语音合成。
2. 由 Codex 为每幕编写 `scenes/<幕 ID>.py`，每个文件一个 ManimGX 场景。按环境变量 `VIDEO_TIMELINE`、`VIDEO_SCENE` 读取本幕制作时间，画面包含教学标注，配音与字幕留给合成。先查[公共组件与主题](../../../docs/components.md)，需要独立思考时可复用[预测与解释模板](../../../templates/predict-explain.md)。参考[横屏分数课](../../../projects/fractions/scenes/)和[竖屏浮力课](../../../projects/buoyancy-scale/scenes/)。命令行只执行已经写好的场景。
3. 运行 `build projects/<项目名> --preview --summary`。检查预览片的实际字幕、配音、关键帧、停顿和接缝。修改 JSON 后重新测时。若语音服务不可用且没有录音，使用 `--preview --silent` 输出明确标注的无配音预览，并说明缺口。
4. 运行 `build projects/<项目名> --summary` 制作正式视频。局部续作时，若已有其他有效片段，用 `render projects/<项目名> --scene <幕 ID>` 重渲染目标幕，再运行 `compose projects/<项目名>`。仅改场景源码时沿用有效制作时间轴和录音。合成提示多个片段过期时逐幕处理。主动核对外部素材和共享依赖，变更时扩大复查范围。
5. 检查本轮退出状态和 `verify.json` 的正文、转场、播放及实测时长。按相同版本参数运行 `quality projects/<项目名> --summary`。先看退出码和 `counts`。按 `pending.fail`、`pending.manual` 的播放位置和证据路径复核，按 `manual_review` 检查全片。需要预期值和实际值时从 `report` 指向的本轮完整报告提取。正常项仍按教学关键点抽查实帧，试听旁白、停顿与转场，证据不足时扩大范围。避免将整份日志和全部截图默认载入对话。
6. 对照[质量检查说明](../../../docs/production.md#质量检查与证据帧)复核未设检查点的镜头、遮挡与实际音画同步。回看成片并更新 `review.md`。按实际完成范围交付 MP4、字幕、工程和检查结果。发生错误后先修复再重试，不把上轮的同名文件当作新结果。

# 教学视频工程协议 0.1.0

[项目首页](../README.md) · [工程模板](../templates/video-project/) · [分镜稿示例](../templates/video-project/storyboard.md) · [解说词示例](../templates/video-project/narration.md)

一部课程对应一个目录。三个 JSON 文件分别回答“做什么课”“每个镜头讲什么”“各项内容何时出现”。它们以 UTF-8 保存，使用 JSON Schema Draft 2020-12。模板已配置相对路径，支持编辑器提示。工具按文件名加载本地 Schema，无需联网获取协议。

## 1. 从模板开始

在工作空间根目录使用 `uv`。脚本声明了 Python 3.11+ 和校验依赖，首次执行可能需要下载。也可在已安装 `jsonschema==4.26.0` 的 Python 环境中用 `python3` 代替 `uv run`。

```sh
# 只读检查示例
uv run scripts/video_project.py check templates/video-project

# 新建工程，项目名使用小写字母开头，可含数字和连字符
uv run scripts/video_project.py init my-lesson

# 编辑新工程中的课程说明和三个 JSON，再校验、导出
uv run scripts/video_project.py check projects/my-lesson
uv run scripts/video_project.py export projects/my-lesson
```

`init` 将示例复制到 `projects/my-lesson/`，同步设置三个 `project_id`，已有目录会拒绝覆盖。初始化时自动创建 `assets/`、`audio/`、`scenes/`、`previews/` 和 `output/`，无需提交空目录占位文件。新工程保留数学样例供替换。把课程改成其他学科时，同步更新两份教学说明、工程配置、分镜和时间轴。

`check` 不修改文件。失败时返回非零退出码，指出出错字段或场景。`export` 先校验，再刷新 `storyboard.md` 和 `narration.md`。它只覆盖带有工具生成标记的稿件。请把人工修改写回 JSON，独立笔记留在 `review.md`。

### 按稳定 ID 读取源稿

```sh
uv run scripts/video_project.py check projects/fractions --summary
uv run scripts/video_project.py check projects/fractions --id scene_02
uv run scripts/video_project.py check projects/fractions --id scene_01/think
uv run scripts/video_project.py check projects/fractions --id scene_02/compare/explain
```

`--summary` 输出单个 JSON，包含全片幕、镜头、动作、旁白和字幕数量，时长、预算口径、时间基准。`--id` 自动启用摘要，先校验整片，再附加指定幕或镜头的分镜与时间轴，或单个动作、旁白事件及其关联字幕。三级 ID 重名时用 `scene_02/compare/action/overlay` 或 `scene_02/compare/narration/explain` 区分。找不到或无法唯一定位时返回非零退出码。

镜头和事件的 `playback_ms` 是按源时间轴和当前转场计算的全片起点。`start_ms` 仍相对于镜头起点。配音后按对应制作目录的时间轴编排动作，已交付版本按[质量报告](production.md#质量检查与证据帧)定位。仅筛选输出，原稿和生成稿都不会被修改。

## 2. 文件与职责

| 相对工程根目录 | 维护方式 | 说明 |
| --- | --- | --- |
| [project.json](../templates/video-project/project.json) | 编辑 | 课程目标、默认渲染器、主题、视频规格 |
| [brief.md](../templates/video-project/brief.md)、[knowledge.md](../templates/video-project/knowledge.md) | 编辑 | 背景、设计取舍、知识依据、例题核算 |
| [storyboard.json](../templates/video-project/storyboard.json) | 编辑 | 场景顺序、镜头构图、动作、解说原文 |
| [timeline.json](../templates/video-project/timeline.json) | 编辑或按配音结果更新 | 每个镜头的时长、动作时间、配音、字幕 |
| `storyboard.md`、`narration.md` | 自动导出 | 两份稿件均列出正文与播放时间范围，按幕和镜头排列 |
| `scenes/`、`assets/`、`audio/` | 制作阶段维护 | 各幕独立源码、本课素材、分段语音。建议按场景 ID 分组 |
| `previews/`、`output/` | 制作阶段生成 | 预览、关键帧、分段视频、最终 MP4 与 SRT。默认不入 Git |
| [review.md](../templates/video-project/review.md) | 编辑 | 当前版本的复核结论与待确认项 |

校验器读取三份 JSON，并在实测模式检查旁白音频路径和文件是否存在。文稿质量、知识正确性、媒体解码和真实音视频同步需要另行检查。

## 3. 项目配置

[project.schema.json](../schemas/project.schema.json) 定义字段类型。三个 JSON 都要求 `version` 为 `0.1.0`、`project_id` 完全一致。`version` 表示协议版本。

- `title`、`subject`、`audience`、`language` 描述课程。语言建议用 `zh-CN` 等语言标签。`objectives` 至少包含一个能检验的学习目标。
- `renderer` 设为 `manimgx`，每幕使用 `scenes/<幕 ID>.py`。如分镜显式指定渲染器，也应使用 `manimgx`。`style` 指定[课堂主题](components.md)，常用 `light` 或 `dark`，保留旧描述的解析方式。
- 可选字段 `art_style` 只接受 `本地风格` 和 `立体插画`。缺省为本地风格，旧工程无需补写。按[选题与观察任务](../.agents/skills/science-video-creator/references/art-direction.md#选择画风)确定。新建可运行 `uv run scripts/video_project.py init my-lesson --art-style 立体插画`。已有工程直接编辑 `project.json`，`check --summary` 显示实际采用的画风。
- `video.width`、`height` 为正整数像素，`fps` 为正数。横屏、竖屏和方形画幅均可。`target_duration_ms` 为目标时长，`tolerance_ms` 为允许的绝对偏差，可设为 0。
- `video.duration_basis` 决定目标和容差的口径。新模板使用 `playback`，含幕间转场。省略字段的 0.1.0 工程与显式 `content` 均按正文校验，无须迁移。若要把旧片改成固定播放时长，保留原件，在副本中显式设置 `playback`，按目标重新分配正文预算并复测配音。

## 4. 分镜协议

[storyboard.schema.json](../schemas/storyboard.schema.json) 用 `scenes[] → shots[]` 表达幕与镜头。数组顺序决定播放顺序。每幕至少有一个镜头。

| 层级 | 字段 | 含义 |
| --- | --- | --- |
| 幕 | `id`、`title`、`objective`、`estimated_duration_ms` | 可独立制作的单元，记录学习目标和时间预算 |
| 幕，可选 | `renderer`、`parameters` | 默认渲染器的局部覆盖，学科专用参数对象 |
| 镜头 | `id`、`visual` | 描述画面内容和空间关系。可用 `assets` 列出素材或组件名 |
| 镜头动作 | `actions[]` 中的 `id`、`text` | 每项描述一次可定时的画面变化。按开始时间排列，允许同步发生 |
| 镜头解说 | `narration[]` 中的 `id`、`text` | 每项是可独立配音的语句。按朗读顺序排列 |

**组件引用。** 设计分镜前按[系列和栏目选库](components.md#按系列和栏目选库)，必要时跨库检索。分库只影响候选范围，无需给 ID 增加领域前缀或更改工程 JSON 结构。在 `assets` 中用完整 ID 记录主要公共组件，如 `["components.astronomy.earth", "components.astronomy.circle_arc", "assets/map.svg"]`。正式 `build` 和 `compose` 会核对以 `components.`、`styles.` 开头的 ID。普通素材名和工程内路径仍可使用。只做方案时将未实现的素材写进画面说明或 `brief.md`，实现入库后再补 ID。

**稳定引用。** ID 以小写英文字母开头，可含小写字母、数字、下划线或连字符。幕 ID 在全片内唯一，镜头 ID 在所属幕内唯一，动作与旁白各自在所属镜头内唯一。定位一段旁白可用 `scene_01/divide/ask`。插入或移动镜头时保留已有 ID，同步调整两份文件的数组顺序。

**跨学科复用。** 参数只承载该幕的输入数据，单位和推导写在知识核查稿。以下都是合法的 `parameters` 示例。

| 学科 | 示范数据 | 可检查的结果 |
| --- | --- | --- |
| 数学 | `{"equal_parts":[2,4],"selected_parts":1}` | 两张等大的纸分别涂亮一份 |
| 物理 | `{"mass_kg":2,"g_m_s2":9.8}` | 画面和旁白中的重力均为 19.6 N |
| 计算机 | `{"input":[5,2],"expected":[2,5]}` | 交换后数组元素与顺序正确 |
| 语文 | `{"phrases":["春风","又绿"],"focus":"绿"}` | 只高亮目标字，保留句中位置 |

普通讲述和静态思考题可省略 `parameters`。没有动作或解说时，保留相应字段并填空数组。

## 5. 时间轴协议

[timeline.schema.json](../schemas/timeline.schema.json) 用 `scene_id`、`shot_id` 关联分镜，每幕每镜必须一一对应、顺序一致。每个镜头有正整数 `duration_ms` 和三条轨道。

| 轨道 | 关联 | 约束 |
| --- | --- | --- |
| `actions[]` | `action_id` 指向分镜动作 | 每个动作恰好排一次，允许多个动作重叠 |
| `speech[]` | `narration_id` 指向旁白，可附 `audio_path` | 每句旁白恰好排一次，同轨不重叠 |
| `captions[]` | `text` 为实际字幕，可附 `narration_id` | 可拆句或独立显示提示。同轨不重叠，关联旁白时与该旁白须有时间交集 |

所有事件使用**镜头内相对毫秒**，按 `start_ms` 升序排列。区间包含起点，不包含终点。起点至少为 0，时长为正整数，起点加时长不能超过镜头时长。相接的两条字幕可共用一个边界。可在轨道内留白，也可像模板的 `think` 镜头一样保留画面、三轨皆空。

- **估算阶段**用 `timing: "estimated"`。每幕镜头时长之和等于该幕预算。配音允许暂缺，时间可调整。
- **实测阶段**用 `timing: "measured"`。完成配音测时后，为每句填写真实时长和工程内路径，如 `audio/scene_01/ask.wav`。原分镜预算留作比较，幕长按各镜头实际时长求和。若重新配音尚未测时，不要将旧值当作实测值交付。
- **两种阶段**都以镜头时长之和为正文，转场总时长为 `1300 × (幕数 − 1)` ms。播放时长为两者之和。按所选口径校验目标和容差。新课先从播放目标扣除转场，再为指定停顿和其余内容分配时间。工具不会静默裁掉旁白或压缩停顿。

**局部修改示例。** 模板第一镜 7000 ms，第二镜思考 5000 ms，下一幕的正文位置从 12000 ms 开始。若第一镜变长 500 ms，下一幕自动从 12500 ms 开始，其内部事件无须改写。正文变为 20500 ms，含转场播放 21800 ms，恰好落在播放目标 21300 ± 500 ms 的上限。若仍在估算阶段，同步把第一幕预算改为 12500 ms。

正文中的事件起点等于前面全部镜头时长之和加上该事件的 `start_ms`。工程根目录的 `timeline.json` 用于编辑，Markdown 审阅稿按该文件导出。配音后另存制作时间轴到 `output/timeline.json` 或 `previews/timeline.json`。源时间轴和制作时间轴均不新增转场镜头。合成时每跨一幕另加 1300 ms，画面、旁白和 SRT 同步顺延。上例中第二幕在成片中从 13300 ms 开始播放，第一镜延长后从 13800 ms 开始。见[默认幕间转场](production.md#默认幕间转场)。

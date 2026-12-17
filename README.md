# LessonFrame · 帧课

**[Codex 使用手册 · 复制提示词开始制作](docs/codex-manual.md)**　续做下一集、只看预览、修改旧片、管理选题和验收。

**[打开视频目录](VIDEOS.md)**　按系列栏目、季号和集号查看本机正片。点击片名播放 MP4，点击栏目名查看排期。正式制作或重新合成成功后自动更新。

**[十万个为什么 · 太空篇第一季](series/hundred-thousand-whys/space/README.md)**　按集号查看成片和后续选题。[系列总目录](series/hundred-thousand-whys/README.md)按栏目分开管理，各篇独立编号。

用 Codex 和 ManimGX 把一句教学需求做成带配音和字幕的动画课。每一幕都能单独修改和渲染。

**方案一 · Codex + 项目级 Skill + 本地视频工具**

**[长期架构原则](AGENTS.md#长期架构原则) · 本地程序优先、AI 按需介入**。本地工具执行可重复的计算、制作和校验。AI 负责理解需求、创作和判断，先看结果摘要，再按需查看证据。

2026-12-17 · **V0.5.1 已完成**。项目级 [science-video-creator](.agents/skills/science-video-creator/SKILL.md) 负责教学设计和编写动画源码，本地工具负责配音、测时、分幕渲染、字幕合成和成片验证。横屏分数课和竖屏浮力课已共用主题系统、动画组件和课堂练习模板。

**[多引擎开发计划 · 分步任务与验收标准](docs/multi-engine-roadmap.md)**　ManimGX 已接入[分幕渲染接口](docs/production.md#分幕渲染接口)，旧工程沿用原命令，无需 Node.js。[V0.5.1 流程审计](docs/workflow-audit.md)已完成。下一步是 [V0.6 · 接入可选的 Remotion](docs/multi-engine-roadmap.md#v06--接入可选的-remotion)。

**[质量检查与修复对照](docs/quality/README.md)**　新课默认按含转场的播放时长定预算，旧工程保留正文口径。[质量检查命令](docs/production.md#质量检查与证据帧)可按幕、镜头和播放时间定位问题，输出报告及证据帧。

**查看样片与复核记录**　[浅色横屏 · 分数比较 20 秒](projects/fractions/review.md) · [深色竖屏 · 称重法求浮力 26 秒](projects/buoyancy-scale/review.md)

**制作与复用**　[可视化组件目录](COMPONENTS.md) · [候选与复核](CANDIDATES.md) · [评分规则](docs/component-reuse.md) · [公共组件与主题](docs/components.md) · [预测与解释模板](templates/predict-explain.md) · [本地制作与局部重渲染](docs/production.md)

**[独立封面](docs/production.md#制作独立封面)**　默认用 Python + ManimGX 直接绘制。仅在用户不满意或明确要求时改用大模型生图。两种方式按[出图标准](.agents/skills/science-video-creator/references/visual-design.md#6-独立封面出图标准)交付 `output/3x4/<片名>.png` 和 `output/4x3/<片名>.png`。运行 `uv run scripts/video_build.py cover projects/satellite-orbit --preview` 可预览卫星课的双版代码绘图。

**[旁白和背景音乐](docs/production.md#组合旁白和背景音乐)**　把一首音频放入 [music/](music/)。制作时加 `--music` 给旁白配乐，加 `--no-narration --music` 只保留音乐和字幕。默认按原分镜配音、不加音乐，`--silent` 输出无声版。

在本机运行 `uv run scripts/video_build.py build projects/fractions` 可重建 `projects/fractions/output/fractions.mp4`。将命令中的工程路径换成 `projects/buoyancy-scale` 可重建竖屏样片。媒体输出不纳入 Git。

[黑洞科普课](projects/black-hole-video/README.md)已接入统一制作流程。七幕共 195 秒，支持 macOS 系统配音和 Piper 华妍。运行 `uv run scripts/video_build.py build projects/black-hole-video --silent` 可另存 1080p60 无声字幕版到 `projects/black-hole-video/output/silent/`。参见[分镜](projects/black-hole-video/storyboard.md)和[实测记录](projects/black-hole-video/review.md)。

在 Codex 对话里用日常语言说明想教什么、教给谁、讲多久。Codex 负责设计课程、编写动画、调用本地工具并检查结果。每部视频保留独立工程，方便以后只改一句旁白或一个镜头。

**从这里开始**　[工程协议与操作说明](docs/video-project.md) · [项目约定](AGENTS.md) · [示例分镜稿](templates/video-project/storyboard.md) · [示例解说词](templates/video-project/narration.md)

**设计与审阅**　[教学设计规范](.agents/skills/science-video-creator/references/teaching-design.md) · [动画视觉规范](.agents/skills/science-video-creator/references/visual-design.md) · [审阅清单示例](templates/video-project/review.md)

**直接试用**　在本工作空间的 Codex 对话里描述想教的内容。也可以在提示词开头加上 `$science-video-creator` 指定使用该 Skill。

> 给初中生设计一个 90 秒的杠杆原理教学视频方案。用跷跷板演示力臂，最后留 5 秒让学生预测哪边会下降。

查看三分钟轮船浮力课的[教学大纲](projects/ship-buoyancy/brief.md)、[完整分镜](projects/ship-buoyancy/storyboard.md)和[核查记录](projects/ship-buoyancy/review.md)。需要续作时可以说“只改 ship-buoyancy 的第三幕，保留总时长和最后的练习”。

在根目录运行以下命令即可只读校验模板。

```sh
uv run scripts/video_project.py check templates/video-project
```

**下次继续开发时**，在这个目录打开 Codex，发送下面这段话即可。

> 按 docs/multi-engine-roadmap.md 继续 LF 开发。先读 README.md、AGENTS.md 和工程协议，核对实际文件。这次只做计划中第一个未完成的子任务，验证后记录结果和下一步。

## 1. 为什么选择方案一

目前以个人创作为主，目标是用最少的工具跑通从一句话到可播放视频的全过程。制作和修改都在同一个 Codex 对话中发起，项目文件保存在本机，换一个会话也能接着做。

| 决定 | 具体做法 |
| --- | --- |
| 直接在 Codex 中制作 | 沿用现有账号和可用额度。首版无需另配模型 API Key，使用 Codex 仍需联网并受账号额度限制。 |
| 用一个 Skill 组织流程 | 把教学设计、分镜、制作、审片写成可重复执行的步骤，由同一个 Codex 分阶段完成。 |
| 用 Python 执行本地操作 | Codex 调用 Python 脚本处理配音、测时、渲染、合成和检查。日常制作时无需手动运行命令，也无需用 Python 启动 Codex CLI。 |
| 用文件保存进度 | Markdown 保存面向人的说明，JSON 保存分镜和时间轴。源码与配置可用 Git 管理。 |

首版暂缓 Web 界面、后端服务、数据库、任务队列和多 Agent 调度。等到确实需要多人协作、远程提交或批量排队，再评估是否增加这些能力。届时仍可复用分镜、脚本和组件。

## 2. 完整工作流的使用目标

**新建视频**

> 给初二学生做一个 3 分钟的凸透镜成像教学视频。用光路动画解释物距变化，最后留 5 秒让学生思考。需要中文配音和字幕。

**局部修改**

> 第三幕光线画得太快。让三条光线依次出现，每条都停一下，保留其他场景和配音。

**交付结果**包括可播放的 MP4、独立 PNG 封面、逐幕视频、可编辑源码、解说词、音频、SRT 字幕、分镜、时间轴和检查报告。交付时列出成片路径、实测规格及仍需人工确认的内容。

## 3. 一部视频的制作流程

| 步骤 | 要做的事 | 留下的结果 |
| --- | --- | --- |
| 1. 确定目标 | 明确受众、先备知识、时长、风格和学生看完后能回答的问题 | `project.json`、`brief.md` |
| 2. 核查知识 | 记录关键结论、公式、单位、适用条件及来源。对可计算的例题独立复算 | `knowledge.md` |
| 3. 写解说与分镜 | 每幕围绕一个教学目标，在分镜中写清旁白、动作和预计时长，安排初步时间轴 | `storyboard.json`、`timeline.json` |
| 4. 先配音再定时 | 默认用 macOS 本地中文语音逐段合成，测量实际时长，加上停顿和答题时间。超时先精简解说或调整分镜 | `audio/`、`timeline.json` |
| 5. 制作动画 | 用 ManimGX 编写各幕 Python 场景，复用公共组件。公式、读数和图形尽量由同一组参数生成 | `scenes/` |
| 6. 预览与修正 | 先用 `manimgx inspect` 看分镜，再渲染 720p、30 fps 预览。抽查运动中间帧、三维遮挡和字幕，按场景修复 | `previews/`、`review.md` |
| 7. 合成与交付 | 按目标规格渲染，通过 FFmpeg 拼接、混音，按全片时间轴生成字幕。用 FFprobe 核对成片，再实际试听、试看 | `output/`、更新后的 `review.md` |

如果配音服务不可用，先交付标明「无配音预览」的视频、解说词和临时字幕。恢复配音后重新测时，再输出正式版本。无法确认的知识点或画面问题要记录下来，供人工复核。

## 4. 工程目录与规划

项目约定放在根目录，工程模板位于 `templates/video-project/`。每部视频的专用内容放在自己的工程里。

```text
lessonframe/
├── README.md                         方案、进度和验收标准
├── VIDEOS.md                         本机正片播放目录
├── AGENTS.md                         项目约定与常用命令
├── docs/video-project.md             工程、分镜与时间轴协议
├── docs/production.md                环境、制作命令与交付检查
├── docs/components.md                教学组件、主题和画幅选择
├── schemas/                          三份 JSON Schema
├── scripts/video_project.py           初始化、校验与审阅稿导出
├── scripts/video_build.py             配音、渲染、合成和验证
├── scripts/renderers/                 分幕渲染接口、注册表与引擎适配器
├── scripts/video_timing.py            实测时间轴与跨幕字幕
├── tests/                            协议和工具的回归测试
├── .agents/skills/science-video-creator/
│   ├── SKILL.md                      何时使用、制作步骤、交付要求
│   ├── agents/openai.yaml            Codex 中的名称、简介和示例提示词
│   ├── evals/evals.json              有声与无声课程的验收用例
│   └── references/                   教学设计、动画视觉规范
├── components/                       通用动画与各学科组件
├── styles/                           字体、色彩、尺寸、字幕安全区
├── templates/                        教学结构和视频工程模板
├── artifacts/                        已完成的本地产物归档，整个目录由 Git 忽略
└── projects/<项目名>/
    ├── project.json                  工程配置和成片规格
    ├── brief.md                      课程背景与需求
    ├── knowledge.md                  知识依据与核算结果
    ├── storyboard.json               各幕的教学目标、镜头设计和解说原文
    ├── timeline.json                 估算或实测时间轴
    ├── narration.md                  导出的分段解说词
    ├── storyboard.md                 导出的分镜稿
    ├── scenes/                       每幕可独立渲染的源码
    ├── assets/                       本片专用素材
    ├── audio/                        分段配音
    ├── previews/                     分镜图、关键帧、预览视频
    ├── output/                       逐幕视频、最终 MP4 和 SRT
    └── review.md                     检查结果、待复核项、修改记录
```

### 如何支持只改一幕

每幕使用稳定编号，例如 `scene_03`。分镜记录这一幕要讲什么、画什么，时间轴记录每段语音和动作实际从何时开始、持续多久。两者通过场景编号和旁白段落编号关联。

| 修改请求 | 需要重新生成的内容 |
| --- | --- |
| 只改第三幕画面，时长不变 | 重渲染第三幕，复用其他片段，重新合成并检查衔接 |
| 改第三幕旁白，时长变化 | 重做相关配音和动画，更新后续片段的起始时间及全片字幕，再合成 |
| 更换全片主题或公共组件 | 找到所有使用该主题或组件的场景，重新渲染并检查布局 |

## 5. 实施路线

按顺序推进。每项完成后勾选，并在对应条目下记录验证日期和产物路径。

- [x] **V0.1 · 建立项目规范和 Skill**
  - [x] 1. 编写 [Codex 项目规范](AGENTS.md)。
  - [x] 2. 定义[工程结构与配置](schemas/project.schema.json)，提供[可复制模板](templates/video-project/)。
  - [x] 3. 定义[分镜协议](schemas/storyboard.schema.json)，通过稳定 ID 关联幕、镜头、动作和旁白。
  - [x] 4. 定义[时间轴协议](schemas/timeline.schema.json)，区分估算与实测，校验三条轨道及全片时长。
  - [x] 5. 编写[跨学科教学设计规范](.agents/skills/science-video-creator/references/teaching-design.md)，将目标、教学证据、练习与评价对应起来。
  - [x] 6. 编写[动画视觉规范](.agents/skills/science-video-creator/references/visual-design.md)，约定构图、配色、字幕、节奏和审片方法。
  - [x] 7. 创建项目级 [science-video-creator](.agents/skills/science-video-creator/SKILL.md)。
  - [x] 8. 验证[自然语言需求到完整制作方案的流程](.agents/skills/science-video-creator/evals/evals.json)。

  2026-12-15 验证记录：[工具](scripts/video_project.py)及[测试](tests/test_video_project.py)覆盖数学分数示例、竖屏算法课、局部改时和错误输入。验证范围为工程协议与审阅稿，不含音视频制作。

  2026-12-15 第 5、6 项验证记录：更新了[课程需求示例](templates/video-project/brief.md)和[分镜稿](templates/video-project/storyboard.md)。用本地语音试读三段解说，用独立的 ManimGX 布局样例抽查横屏分数课和竖屏数组交换。调整竖屏下标位置后，移动数字不再遮住抽查帧中的文字。模板保留估算时间轴，完整成片与音画同步留待后续验证。

  2026-12-15 第 7、8 项验证记录：Skill 通过格式校验，Codex 在工作空间根目录列出该项目级技能并显示已启用。凸透镜课已导出 6 幕 17 镜头方案，18 段旁白与 49 条字幕逐段核对。隔离测试的 30 秒竖屏算法课无语音，20–24 秒留给学生作答。两例均验证到制作方案阶段。

- [x] **V0.2 · 跑通本地工具**。完成环境检测、中文配音、语音测时、单幕渲染、跨幕字幕、合成、成片验证和 Skill 集成。

  2026-12-15 验证记录：[两幕分数课](projects/fractions/review.md)完成 720p30 预览和 1080p60 正式输出。20 秒、1200 帧、6 条字幕，已试听并抽查关键帧。独立重渲染第二幕后重新合成，第一幕文件保持不变。工具测试覆盖静止尾帧、语音超时、跨幕字幕和无声合成。

- [x] **V0.3 · 复用画面和教学结构**。提供[标题、读数、公式与课堂练习](components/classroom.py)、[受力箭头、测力计和水槽](components/physics.py)、[镜头计时](components/lesson.py)、[深浅主题与安全区](styles/classroom.py)和[预测与解释模板](templates/predict-explain.md)。

  2026-12-15 验证记录：[横屏分数课](projects/fractions/review.md)与[竖屏浮力课](projects/buoyancy-scale/review.md)完成短边 720 px、30 fps 预览和短边 1080 px、60 fps 正式输出，分别为 20 秒和 26 秒。已试听、抽查实帧并完整解码。重渲染浮力课第二幕后第一幕哈希未变。17 项回归测试通过，包含方形画幅 ManimGX 检查、读数跨位、箭长比例、练习停顿、公共源码变更后过期片段拒用。

- [x] **V0.4 · 质量检查与时间轴完善**。区分正文、转场、播放与媒体实测时长。支持对文字边界、读数和字幕设置检查点。

  2026-12-17 验证记录：[三个错误样例与修复对照](docs/quality/README.md)经过实际渲染、合成和抽帧。旧片复验、七幕累计取整、语音超时与字幕顺延均已验证。48 项回归测试通过。

- [x] **V0.5 · 解耦 ManimGX**。通过[注册表](scripts/renderers/__init__.py)按工程默认值或幕级覆盖选择渲染器，兼容旧片段签名。

  2026-12-17 验证记录：[横竖屏旧工程验收](docs/multi-engine-roadmap.md#v05--解耦-manimgx)通过。隔离 Node.js 后，两课副本均完成预览、正式构建、第二幕重渲染和重新合成，第一幕哈希未变。53 项回归测试通过。

- [x] **V0.5.1 · 本地程序优先与 Token 消耗优化**。支持[按 ID 读取源稿](docs/video-project.md#按稳定-id-读取源稿)、[配音与制作摘要](docs/production.md#先看制作摘要)和[质量摘要](docs/production.md#质量检查与证据帧)。

  2026-12-17 验证记录：[两课副本对照](docs/workflow-audit.md)中，送审文本从 14423 降到 8660 字节，减少约 40%。实际 Token 用量未测。对应预览、字幕、配音和质量报告逐字节一致。局部修改只重画第二幕，60 项回归测试通过。

后续按[多引擎开发计划](docs/multi-engine-roadmap.md)逐项验证。下表只记录里程碑，子任务和证据保存在计划中。

| 阶段 | 验收目标 |
| --- | --- |
| V0.6 | 接入可选的 Remotion，验证单幕渲染及统一视觉规范 |
| V0.7 | 按幕混合渲染，验证依赖变更、局部重渲染与合成 |
| V0.8 | 跨引擎复用科学模型、数据和视觉资产 |
| V0.9 | 由 Agent 完成引擎选择、预览、问题定位、修复与复查 |
| V1.0 | 通过下方轮船课验收，另用一部混合渲染课程验证端到端制作和局部修改 |

## 6. V1.0 验收用例

首个计划用例为《为什么万吨轮船不会沉入海底？》，面向初二学生。下表是原始正文预算，合计 180 秒。现行六次转场另占 7.8 秒，要达到 180 秒播放目标，正文应重新分配为 172.2 秒。制作时按配音实测调整，保留最后的思考时间。

| 幕 | 教学任务 | 预算 |
| --- | --- | ---: |
| 01 | 对比铁块下沉和轮船漂浮，引出问题 | 18 秒 |
| 02 | 用浸没立方体上下表面的压力差解释浮力 | 30 秒 |
| 03 | 联动溢水量和测力计读数，解释阿基米德原理 | 32 秒 |
| 04 | 对比上浮、下沉、悬浮和漂浮的受力条件 | 25 秒 |
| 05 | 保持铁的质量不变，展示空心船体如何增大排水能力 | 30 秒 |
| 06 | 计算万吨轮船在淡水中的排水体积，演示装货后吃水加深 | 25 秒 |
| 07 | 提问驶入海水后吃水如何变化，留 5 秒思考再解释 | 20 秒 |

**通过标准**

- [ ] 成片能正常播放，时长 178～182 秒，分辨率 1920 × 1080，目标帧率 60 fps。
- [ ] 七幕齐全。知识、计算、单位和受力方向经过复核。旁白、字幕、公式和画面读数一致。
- [ ] 中文清晰，无显著遮挡或越界。关键动作与讲解同步，答题停顿完整。
- [ ] 可以单独修改第五幕并重新合成。其他六幕的视频片段保持不变。
- [ ] 交付文件齐全，记录依赖版本、重渲染方法、检查结果及未解决的问题。

这组时长和规格属于首个验收用例。后续课程按各自的受众、题材和发布要求设置。

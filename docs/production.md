# 配音、渲染与合成

[项目首页](../README.md) · [可视化组件目录](../COMPONENTS.md) · [公共组件与主题](components.md) · [工程协议](video-project.md) · [两幕样片工程](../projects/fractions/) · [制作脚本](../scripts/video_build.py)

## 打开视频目录

在本机打开[视频目录](../VIDEOS.md)，点击片名播放 MP4，点击栏目名查看选题和排期。每次在 `projects/` 下执行正式 `build` 或 `compose` 并通过成片验证后，工具会刷新目录。

目录按[系列总目录](../series/hundred-thousand-whys/README.md)的栏目顺序展示有本机正片的栏目。各篇按季号、集号升序排列，同一集的不同声音版本各有一个链接，最近更新的版本在前。栏目中的独立作品排在分集之后。没有登记归属的工程集中显示在末尾的“未归类”。

系列片在对应栏目的 `topics.json` 中登记 `project`、`season` 和 `episode`。状态为“制作中”或“已成片”且本机已有正片时，工具按工程目录名匹配。独立作品只需在[分类配置](../series/hundred-thousand-whys/categories.json)的对应栏目下，把工程目录名加入 `standalone_projects` 数组，不占集号。同一工程只能登记一次。

调整归类、排期或手动导入、改名、移除视频后，运行 `uv run scripts/video_build.py catalog` 即可刷新，无需重新渲染。目录收录各工程 `output/` 及其 `silent/`、`music-only/`、`narration-music/` 中的完整 MP4，跳过预览和分幕片段。视频文件保存在本机，单独下载 Markdown 无法播放。

## 组件检查

制作场景和封面时，按[系列和栏目选库](components.md#按系列和栏目选库)，按需跨库复用。新素材在所属领域登记一次。正式 `build` 和 `compose` 在写入输出前只读核对所有分库、栏目配置、公共接口、图鉴和分镜中的公共 ID，允许使用默认检索范围之外的已登记组件。预览不触发这项检查。单独制作封面或只交预览时，交付前自行运行 `uv run scripts/component_catalog.py`。程序不会把课程私有代码自动搬入公共库。

遇到未登记接口先补元数据，参数或图鉴过期用 `uv run scripts/component_catalog.py --sync`，图形变化用 `--write --only 样例名`。共享源码变化后按下文重渲染受影响的幕。仅更新检索词或图鉴不会使分幕缓存失效。

## 从已有样片开始

在工作空间根目录执行。以下命令会刷新样片的预览和正式输出，保留原始分镜、解说、时间预算和场景源码。

```sh
uv run scripts/video_build.py doctor
uv run scripts/video_build.py build projects/fractions --preview
uv run scripts/video_build.py build projects/fractions
uv run scripts/video_build.py verify projects/fractions
```

`build` 依次完成校验、旁白合成与测时、字幕导出、各幕渲染、全片拼接、字幕烧录、音频编码及完整解码检查。每个工程都要有可执行的场景源码。新课由 Codex 根据分镜编写这些文件，命令行工具没有调用大模型，也不会自行把任意文字转换为场景。

## 默认幕间转场

预览和正式合成时，前一幕末帧停留 1 秒，再用 0.3 秒交叉淡化到下一幕首帧，随后完整播放下一幕。最后一幕结束后直接收尾。同一幕内的镜头不加转场。转场期间旁白和字幕留空，背景音乐连续播放。

分镜预算和 `timeline.json` 只计算各幕内容。成片时长等于内容时长加上 `1.3 秒 × (幕数 − 1)`。有固定成片时长要求时，编排分镜前先扣除这段时间。已有成片保持原样，主动执行 `build` 或 `compose` 时才会按新规则合成并替换对应版本。

新模板按 `video.duration_basis = playback` 校验目标。旧工程省略此字段或使用 `content` 时，目标只约束正文。旧片运行 `verify` 时优先读该声音版本自己的 `verify.json`，其次参考制作计划。无转场旧片的转场总时长为零。复验只更新报告，重新合成才加入现行转场。恢复旧片字幕时给 `subtitles` 指定相同的声音版本。

`plan.json` 和 `verify.json` 的 `content_ms`、`transition_ms`、`playback_ms` 分别表示正文、转场总计和计划播放时间。验证报告另保留 `timeline_ms` 作为播放时间的兼容字段，`duration_ms` 是 FFprobe 实测视频流时长。成片帧数按累计播放毫秒换算取整，可能有不足一帧的量化差异。

## 环境

- 这套流程在 Apple Silicon Mac 上验证。入口脚本通过 `uv` 声明 Python 3.11+、`jsonschema`、`ffmpeg-binaries` 和 `edge-tts`。首次运行需要下载，后续可复用本地缓存。无需额外启动服务。
- 渲染使用 PATH 中的 `manimgx`。本机验证版本为 0.1.1。缺少时可用 `uv tool install --python 3.14 manimgx==0.1.1`。渲染会执行工程内 Python 代码，先检查外部导入的脚本。
- 默认用 Edge TTS 的 `zh-CN-YunjianNeural`（云健）。`voice` 和 `build` 优先使用源时间轴的 `audio_path`，再查本地缓存。只有需要新合成的旁白才逐句发送到微软语音服务。离线制作可指定下文的 Piper 模型。无声版和纯音乐版跳过配音。
- 用 `--voice` 选择其他音色。语速默认 `+0%`，可在分镜中按幕设置 `parameters.edge_rate`（如 `"+5%"`），或用 `--rate=+10%`、`--rate=-5%` 覆盖全片。更换音色或语速后用相同选项执行 `voice` 和 `build`，按实测时间检查超时句。
- `doctor` 检查本地工具并显示默认音色。加 `--check-voice` 会联网合成固定短句“语音测试。”并检查转码结果，无需提供课程。默认用脚本依赖所带 FFmpeg 和 FFprobe。也可分别通过环境变量 `FFMPEG`、`FFPROBE` 指向本机可执行文件，需支持 libx264、AAC、subtitles 滤镜及中文字体。

## 分幕渲染

[ManimGX 渲染脚本](../scripts/video_renderer.py)读取 `scenes/<幕 ID>.py`，跟踪场景和公共组件的源码依赖。每幕输出无声 MP4 和检查点，合成时统一加入声音、字幕与转场。

分幕与 ManimGX 封面共同读取[工程画风](video-project.md#3-项目配置)，由渲染器传入 `VIDEO_ART_STYLE`。切换画风时按[场景组织说明](components.md#按画风组织场景)核对造型和依赖，重新 `build`。分幕签名区分画风，`compose` 会拒绝混用旧片段。预览和正片仍使用原工程路径，切换画风后同一输出位置会被更新。

制作目录的 `scenes/<幕 ID>.json` 记录片段签名。`compose` 检查源码依赖、签名和媒体，片段过期时先用 `render --scene` 重新制作相应幕。

## 制作独立封面

按[独立封面出图标准](../.agents/skills/science-video-creator/references/visual-design.md#6-独立封面出图标准)制作。每集只交付两张独立 PNG，所有声音版本共用，与正片画幅无关。文件名用 `project.json` 的完整片名加 `.png`，包括标点。

| 比例 | 正式文件 | 预览文件 |
|---|---|---|
| 3:4 | `output/3x4/<片名>.png` · 1200 × 1600 | `previews/3x4/<片名>.png` · 720 × 960 |
| 4:3 | `output/4x3/<片名>.png` · 1600 × 1200 | `previews/4x3/<片名>.png` · 960 × 720 |

### 默认用 Python + ManimGX

新制或单独重做封面时，优先在工程根目录编写 `cover.py`，参考[卫星课](../projects/satellite-orbit/cover.py)。继承 `CourseCover`，在 `draw_cover(self, project, w, h)` 中按实际画幅构图，用 `self.add_title(project["title"], w, h, split_after="，")` 指定断行位置，省略 `split_after` 时自动断行。缺少专用源码时使用[通用场景](../components/cover.py)。两版均由 ManimGX 绘制图形和文字，FFmpeg 分别取静态场景首帧。无需插画、配音或正片。

```sh
# 单独出图。预览只写入 previews，正式命令会替换两张同名封面
uv run scripts/video_build.py cover projects/<项目名> --preview
uv run scripts/video_build.py cover projects/<项目名>
```

### 用户不满意或明确要求大模型直接出图时

仅在这两种情况下，由 Codex 使用生图工具分别制作两版无字插画。在工程的 `assets/cover/` 准备以下文件。

- `3x4.png` 和 `4x3.png` 为对应比例的无字底图。竖版上方、横版左上方留出标题空间。
- `title.txt` 为 UTF-8 纯文本，按语义写两行，两版默认共用。横版需要独立断行时另写 `title-4x3.txt`，允许两或三行。各文件去掉换行后必须完全等于片名。

```sh
uv run scripts/video_build.py cover projects/<项目名> --cover-source ai --preview
uv run scripts/video_build.py cover projects/<项目名> --cover-source ai
```

`--cover-source ai` 只用本地底图和 FFmpeg 排字导出，不联网生图。使用 macOS 的 Hiragino Sans GB 粗体。换机后如发生字体替换，复查字宽与断行。缺少素材时报错，两种制作方式不会因旧素材存在或渲染失败而自动切换。

### 复用与交付

- `build` 默认用 ManimGX 新制封面。已有同名定稿时先校验并复用，预览从定稿缩小。只有一版或文件损坏时提示修复。单独校验复用可运行 `uv run scripts/video_build.py cover projects/satellite-orbit --cover-source reuse`。
- 随正片重新出图时，给 `build` 加 `--cover-source manimgx`，或按上述条件加 `--cover-source ai`。只重做正片且跳过封面检查时用 `--no-cover`。`compose` 只重合成正片。
- 两张 PNG 均通过尺寸和解码检查后才替换同名文件。执行 `cover` 不改 MP4、分镜、配音或字幕。原图和缩略图均需目视检查，结果记入 `review.md`。

## 组合旁白和背景音乐

预览和正式制作默认使用 Edge TTS 云健（`zh-CN-YunjianNeural`）配音，合成时人声增加 **1 dB**，背景音乐使用 [music/periodic.mp3](../music/periodic.mp3)，音量为原曲的 **40%**。增益只在合成时施加一次，保留分句录音与 `narration.wav` 的原始电平。

音乐目录可以保留多首曲子和同名 WAV。默认只读取 `periodic.mp3`，文件缺失时会提示。按需在 `build` 或 `compose` 中用 `--music-file music/science.mp3` 指定其他曲目。支持 MP3、WAV、M4A、AAC、FLAC、OGG、Opus 和 AIFF。关闭配乐时无需提供文件。

旁白和配乐默认同时开启，四种组合均保留已有字幕。以下命令以含旁白的分数课为例。

| 声音 | 追加到 `uv run scripts/video_build.py build projects/fractions` 的参数 | 正式成片目录 |
| --- | --- | --- |
| 无声 | `--no-narration --no-music` 或 `--silent` | `output/silent/` |
| 仅音乐 | `--no-narration --music` | `output/music-only/` |
| 仅旁白 | `--no-music` | `output/` |
| 旁白与音乐 | 省略声音参数或用 `--narration --music` | `output/narration-music/` |

加 `--preview` 时把表中的 `output/` 换成 `previews/`。分镜本来没有旁白时，`--narration` 不会新增解说，开启音乐的成片仍存入 `music-only/`。`--silent` 表示完全无声，不能搭配 `--music`。

配乐从片头开始，短曲循环，长曲裁至全片时长。保留原曲的音量变化，不额外添加淡入淡出。含旁白版和纯音乐版的配乐音量倍率均默认 0.40。`build` 和 `compose` 可用 `--music-volume` 调整，取值大于 0 且不超过 1。倍率作用于原曲，换曲后需试听旁白与配乐的相对音量。

音乐只在合成时加入。分步制作时保持旁白开关一致，打开旁白从常规目录读取制作时间轴和画面，关闭旁白从 `silent/` 读取。若已有对应的有效分幕片段，只改音乐或音量可直接执行以下命令，无需重做配音或渲染场景。

```sh
uv run scripts/video_build.py compose projects/fractions --music-file music/periodic.mp3 --music-volume 0.40
uv run scripts/video_build.py verify projects/fractions --music
```

音乐版目录单独保存 MP4、SRT 和 `verify.json`，保留原来的无配乐成片。验证报告中的 `narration`、`music` 表示制作选项与实际旁白有无，音轨检查核对合成后的 AAC 和时长。两种声音混在同一条音轨里，仍需试听内容。

## 制作无声视频

无论分镜中是否有旁白，制作无声版都用 `--silent`。工具按工程根目录的 `timeline.json` 渲染并烧录已有字幕，跳过语音合成和混音。MP4 不含音轨，独立 SRT 与视频放在同一目录。字幕时间跟随源时间轴，可能与配音测时后的版本不同。

```sh
uv run scripts/video_build.py build projects/black-hole-video --preview --silent
uv run scripts/video_build.py build projects/black-hole-video --silent
uv run scripts/video_build.py verify projects/black-hole-video --silent
```

预览写入 `previews/silent/`，正式版写入 `output/silent/`。正式规格由 `project.json` 决定，黑洞课为 1920 × 1080、60 fps。分步执行 `voice`、`render`、`compose`、`subtitles` 和 `verify` 时都带上 `--silent`，预览另加 `--preview`。其中 `voice --silent` 只准备时间轴和字幕。

## 可选的 Piper 语音

给 `voice` 或 `build` 传入 `--model`，使用本地 ONNX 模型和相邻的同名 `.onnx.json`。模型只在需要合成新语句时加载。可用 `--length-scale` 指定全片统一的发音时长系数，默认 1.0。Piper 忽略 Edge 音色和分幕语速，不能与 `--rate`、`--no-narration` 或 `--silent` 同用。已有录音仍然优先。分段缓存区分文本、Piper 版本、模型、配置和发音时长系数。测时、分幕渲染与合成步骤相同。

以下使用[黑洞课](../projects/black-hole-video/README.md)的华妍模型。其他课程可按需选择不同模型。

```sh
uv run --with piper-tts==1.9.1 scripts/video_build.py voice projects/black-hole-video \
  --model "$HOME/.cache/lessonframe/zh_CN-huayan-medium.onnx" --length-scale 0.89
```

## 制作一部新课

1. 使用 [Skill](../.agents/skills/science-video-creator/SKILL.md) 创建并校验工程。先运行 `uv run scripts/video_build.py voice projects/<项目名>`。查看每句话的预算和实测用时，定位超时句。
2. 按 `output/timeline.json` 编写场景。每幕一个 `scenes/<幕 ID>.py`，每个文件中定义一个可渲染的 ManimGX 场景。示例见 [分纸](../projects/fractions/scenes/scene_01.py)、[叠放](../projects/fractions/scenes/scene_02.py)、[共用画面](../projects/fractions/scenes/paper.py)和[镜头计时](../components/lesson.py)。
3. ManimGX 公共组件和练习模板见[使用说明](components.md)。通过环境变量 `VIDEO_TIMELINE` 取得本轮制作时间轴路径，`VIDEO_SCENE` 取得幕 ID。按 `scene_id` 选取本幕，再按 `shot_id`、`action_id` 关联动作。每个镜头都从零计算毫秒。动画结束后补足剩余停留时间。两幕接缝使用一致构图。
4. 场景文件只绘制画面与教学标注，保留字幕区。合成阶段只取各幕视频流，统一使用全片的配音和字幕。需要修改正式录像的素材、配音或字幕时，请改工程源文件后重新制作。
5. 先运行 `build --preview`，检查画面中间帧、音画节奏和镜头接缝，再执行正式 `build`。把实际核查结果记入 `review.md`。用下方的质量检查命令核对关键时刻，记录仍需人工判断的项目。

### 先看制作摘要

```sh
uv run scripts/video_build.py voice projects/fractions --preview --summary
uv run scripts/video_build.py build projects/fractions --preview --summary
```

`voice` 和 `build` 加 `--summary` 后，成功时标准输出为单个 JSON。按 `speech.generated`、`cached`、`provided` 区分新合成、缓存命中和源时间轴指定的录音。`speech.overruns` 列出超出单句预算的 ID、实测和预算毫秒。即使能利用空隙容纳超时句，也要核对后续动作和字幕。`build` 仍全量渲染，`rendered` 为重画幕数。

`log` 指向本轮逐句、逐幕的主控输出，保存在对应目录的 `voice.log` 或 `build.log`，同名日志随下次成功的摘要命令刷新。按 `timeline` 或 `report` 查看制作时间轴或验证报告。失败时先查退出码和标准错误，旧结果可能仍在。省略 `--summary` 保留原有终端输出。

## 调整时间与修改单幕

源 `timeline.json` 保留可编辑预算。制作时间轴另存为 `output/timeline.json`，引用的音频路径仍相对于工程根目录。逐句音频按 48 kHz 单声道 PCM 测量，向上取整到毫秒。Edge TTS 返回的 MP3 先去掉首尾连续的零采样，再转为 48 kHz 单声道 PCM WAV，保留句中停顿。缓存按引擎、版本、音色、语速和原文区分，放在 `audio/generated/` 下。网络失败时重试原命令即可复用已合成的语句。

- 旁白较短时保持下一句原定起点。较长时先用剩余空隙，必要时顺延后续语句和镜头结束位置。独立思考镜头不缩短。超过全片容差时制作失败，需精简超时语句或重新分配预算。
- 关联字幕按原句内的相对时间缩放。独立字幕、动作仍沿用原定的镜头内时间。语音测时只有整句精度，调整解说后要复核关键词和动作是否对齐。成片字幕和旁白起点累加此前所有镜头的实际时长和幕间转场时长。
- 修改任一工程 JSON 后先运行 `voice` 更新制作时间轴，再渲染变化的幕。只改场景 Python 时可直接 `render --scene`。修改多个镜头共用的脚本、素材或主题后，优先完整 `build`。不会自动追踪所有外部素材变化。

```sh
uv run scripts/video_build.py voice projects/fractions
uv run scripts/video_build.py render projects/fractions --scene scene_02
uv run scripts/video_build.py compose projects/fractions
```

`render` 省略 `--scene` 时渲染全部场景。`compose` 会比对本幕源码、同目录公共 Python 文件、静态绝对导入的公共组件与主题源码、分镜、风格、时间与输出尺寸，列出缺失或签名过期的片段并拒绝合成。只恢复字幕文件可单独执行 `uv run scripts/video_build.py subtitles projects/fractions`。分步制作预览时，所有命令均带 `--preview`。

## 输出和验证

预览位于 `previews/`，短边最多 720 px、30 fps。正式输出位于 `output/`，沿用工程尺寸和帧率。默认旁白配乐版的 MP4、SRT 和验证报告位于 `output/narration-music/`，分幕画面、制作时间轴和旁白音频保留在 `output/` 下。H.264 输出要求宽高均为偶数。制作目录由 Git 忽略，重新制作会刷新同名输出，需要保留的版本请另存。

| 文件 | 内容 |
| --- | --- |
| `<项目名>.mp4` | H.264 成片，字幕已烧入画面，有旁白或音乐时含 AAC 音轨 |
| `scenes/<幕 ID>.mp4` | 供合成的独立画面，旁白和字幕在最后合入 |
| `scenes/*.storyboard*.png` | ManimGX 自动导出的分镜检查图 |
| `timeline.json`、`subtitles.srt` | 本轮制作时间轴与独立字幕，播放成片时无需重复加载 |
| `narration.wav` | 含间隔与停顿的全片配音，仅有旁白时生成，不含音乐 |
| `plan.json`、`scenes/*.json` | 制作输入与分段校验信息 |
| `verify.json` | 媒体参数、解码检查结果与计划时长 |

合成按累计镜头时长换算幕边界帧，保留 ManimGX 的静止尾帧。正式片先在临时目录完成编码、核对视频时长、尺寸、帧率、帧数、音轨和完整解码，再替换旧片。制作失败时旧片可能仍在，不能仅凭文件存在判断本轮成功。

## 质量检查与证据帧

按成片的画幅与声音版本运行 `quality`。例如已有分数课纯音乐版时，可执行以下命令。

```sh
uv run scripts/video_build.py quality projects/fractions --no-narration --music
```

制作预览时再加 `--preview`。该命令复验媒体、核对该版本独立 SRT 与制作时间轴，在 MP4 同目录生成 `quality.json` 和 `quality/frame-*.png`，保留原成片和 `verify.json`。异常返回非零退出码。报告给出幕、镜头、播放毫秒、从零开始的帧号、类型及相对证据路径。未设检查点的镜头抽取中间帧，标记为 `manual`。检查结果只代表本次运行，修改后需重新合成和复查。要保留修复前证据，先另存报告和对应图片目录。

推荐用 `uv run scripts/video_build.py quality projects/fractions --preview --summary` 审查对应有声预览。正式版去掉 `--preview`，其他声音版本保留原声音参数。单行 JSON 中的 `counts.pass`、`counts.fail`、`counts.manual` 只计完整报告的 `checks`。独立 SRT 是否一致见 `srt_matches`，全片复查提示 `manual_review` 另列。无检查点的镜头只计待复核。

按 `pending.fail` 和 `pending.manual` 读取幕、镜头、时间、帧号和证据。证据路径相对 `report` 所指的完整报告目录。未省略任何实际检查或证据帧。检查发现异常时仍输出 JSON 并返回 1。媒体或工程校验提前失败时可能没有 JSON，先检查标准错误。

可在 ManimGX 场景中给稳定画面添加检查点。使用制作时间轴的镜头字典，时间相对该镜头。示例取自[测试卡](../tests/fixtures/quality_scene.py)，其中 `display` 由 `components.classroom.reading` 生成。

```python
from components.quality import check_caption, check_reading, check_text

check_text(shot, 400, label, "测力计示数")
check_reading(shot, 400, display[0], "force_n")
check_caption(shot, 400, "示数是 4 牛。")
```

- `text_bounds` 比较调用时的对象边界与当前画幅的安全区。默认演示区，可用 `zone="title"` 或 `zone="captions"`。适用于固定正视相机。
- `reading` 按 DecimalNumber 的显示小数位比较实际值与本幕 `parameters.force_n`。预期值应来自独立核算。
- `caption_sync` 检查指定时刻的时间轴字幕，传 `None` 检查留白。`srt` 另查交付文件的条目、文本与起止时间。

选择对象已完成排版或更新的时刻调用，确保该状态在给定时间可见。工具在渲染时记录对象，合成时把检查点和工程、时间轴、影片摘要保存在该版本的 `verify.json`。加入检查点后需要重渲染对应幕。工具不做 OCR，无法凭旧 MP4 推断对象值。即使没有自动异常，仍须检查实际字形、运动遮挡、水印、知识依据、烧录字幕及听感。

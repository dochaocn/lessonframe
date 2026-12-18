# LessonFrame · 帧课

用 Codex 和 ManimGX 制作教学动画。每集的分镜、时间轴、场景源码和成片都在 `projects/<项目名>/`。

[播放正片](VIDEOS.md) · [系列选题与排期](series/hundred-thousand-whys/README.md) · [Codex 使用手册](docs/codex-manual.md) · [组件图鉴](COMPONENTS.md) · [结构化索引](components/catalog.json) · [选材与入库](docs/components.md)

## 用 Codex 制作

在工作空间打开对话，说明题目、受众、时长、画幅、声音和交付范围。可以直接使用下面的提示词。

> 继续《十万个为什么》太空篇下一集，沿用系列规格，先做预览，确认后再出正片。

> 只改 fractions 的第二幕，让纸片移动慢一点。保留总时长，先给我看纯音乐预览。

每集可选[本地风格或立体插画](.agents/skills/science-video-creator/references/art-direction.md#选择画风)。例如“这集用立体插画，沿用太空篇深色主题”。已有工程缺省沿用本地风格。[工程配置](docs/video-project.md#3-项目配置)与[双风格场景示例](docs/components.md#按画风组织场景)可供手动制作时参考。

设计画面前按[系列和栏目选库](docs/components.md#按系列和栏目选库)，例如 `uv run scripts/component_catalog.py --category space --find 航天员 失重`。已登记工程可改用 `--project 工程名`，跨领域用 `--domain 领域ID` 追加分库。新素材有复用价值就随首次制作入库。正式制作前自动校验组件库。

## 本地命令

从根目录运行。首次使用先看[环境配置](docs/production.md#环境)。下面用分数课检查工程、预览画面，正式输出保持原样。

```sh
uv run scripts/video_build.py doctor
uv run scripts/video_project.py check projects/fractions --summary
uv run scripts/video_build.py build projects/fractions --preview --no-narration --music
```

预览写入 `previews/`。去掉 `--preview` 可正式制作，会替换 `output/` 下对应版本并刷新[视频目录](VIDEOS.md)。默认用 Edge TTS 的 `zh-CN-YunjianNeural`（云健）按分镜配音，合成时人声 +1 dB，配乐为 `music/periodic.mp3`，音量 40%。新合成的旁白会发送到微软语音服务，已有录音和缓存可直接复用。运行 `uv run scripts/video_build.py doctor --check-voice` 可联网试读。

默认旁白加配乐版输出到 `output/narration-music/`。用 `--no-music` 只保留旁白，`--no-narration --music` 只用音乐，`--silent` 保留字幕并去掉音轨。

**修改旧片前**先看原版的 `verify.json`。当前合成每次换幕增加 1.3 秒，早期无转场的正片重制后会变长。纯音乐版成片位于 `output/music-only/`，其时间轴和分幕画面在 `output/silent/`，请一起保留。

[新建工程与分镜协议](docs/video-project.md) · [配音、封面与合成](docs/production.md) · [修改单幕](docs/production.md#调整时间与修改单幕) · [工作约定](AGENTS.md)

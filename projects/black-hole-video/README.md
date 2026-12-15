# 为什么黑洞的照片长这样？

[教学目标](brief.md) · [知识核查](knowledge.md) · [分镜](storyboard.md) · [解说词](narration.md) · [检查记录](review.md)

七幕中文科普课，195 秒。正式片输出到 `output/black-hole-video.mp4`，已烧录字幕。播放器无需再次加载 `output/subtitles.srt`。媒体文件由本机生成，不纳入 Git。

## 在工作空间根目录制作

使用本机 ManimGX 0.1.1、苹方和 uv，FFmpeg 由统一工具提供。系统配音为 Tingting，语速见各幕 `parameters.say_rate`。

```sh
uv run scripts/video_build.py doctor
uv run scripts/video_project.py check projects/black-hole-video
uv run scripts/video_build.py voice projects/black-hole-video
uv run scripts/video_build.py build projects/black-hole-video --preview
uv run scripts/video_build.py build projects/black-hole-video
```

## 复现本次交付的 Piper 版

本机已缓存[华妍 medium 模型](https://huggingface.co/rhasspy/piper-voices/tree/main/zh/zh_CN/huayan/medium)。换机时将 `zh_CN-huayan-medium.onnx` 和 `zh_CN-huayan-medium.onnx.json` 放在同一目录，按实际路径设置变量。课程入口会调用统一工具，以 0.89 的发音时长系数合成全片。切换配音后须重新构建。

```sh
model="$HOME/.cache/lessonframe/zh_CN-huayan-medium.onnx"
python3 projects/black-hole-video/render.py --model "$model" --audio-only
python3 projects/black-hole-video/render.py --model "$model" --preview
python3 projects/black-hole-video/render.py --model "$model"
```

默认使用系统语音。模型生成时长可能略有波动，超出 195 秒会停止制作，保留原录音供检查。

## 无声版（保留字幕）

```sh
python3 projects/black-hole-video/render.py --preview --silent
python3 projects/black-hole-video/render.py --silent
open projects/black-hole-video/output/silent/black-hole-video.mp4
```

第一条生成 720p30 预览，第二条可单独运行，等同于 `uv run scripts/video_build.py build projects/black-hole-video --silent`。正式版为 1080p60，无音轨。画面和字幕使用源时间轴，结果分别保存在 `previews/silent/` 与 `output/silent/`，有声版保持不变。局部重渲染无声版时，下面的两条命令都要加 `--silent`。

## 只改一幕

先有完整构建，再按下列示例修改第五幕画面。预览模式下为两条命令都加上 `--preview`。

```sh
uv run scripts/video_build.py render projects/black-hole-video --scene scene_05
uv run scripts/video_build.py compose projects/black-hole-video
```

- 在 [storyboard.json](storyboard.json) 编辑旁白与分镜，在 [timeline.json](timeline.json) 维护动作、语音预算和字幕。全片从同一组 ID 导出，源时间轴保留估算值。修改后运行 `uv run scripts/video_project.py export projects/black-hole-video`，再按对应语音方案重测和制作。
- [scenes](scenes/) 的七个独立入口通过 `components.lesson.Shot` 读取本轮制作时间轴。共用几何在 [paths.py](scenes/paths.py)，绘图和版式在 [visuals.py](scenes/visuals.py)。更改共用代码或 [EHT 图像](assets/m87.jpg) 后全量重建。
- 源码包里的 `script.json` 和 `scenes/story.py` 已拆入标准工程，不再单独维护。图片署名为 EHT Collaboration，参见 [ESO 图像页](https://www.eso.org/public/images/eso1907a/)。

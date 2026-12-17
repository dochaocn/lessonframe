# 为什么黑洞的照片长这样？

[教学目标](brief.md) · [知识核查](knowledge.md) · [分镜](storyboard.md) · [解说词](narration.md) · [检查记录](review.md)

本课正文 195 秒。[现有正片](output/music-only/black-hole-video.mp4)只含配乐，重制前请查看[转场规则](../../docs/production.md#默认幕间转场)。

## 可选旁白

系统语音 Tingting 使用各幕的 `parameters.say_rate`。如需 Piper 华妍，请将 [medium 模型](https://huggingface.co/rhasspy/piper-voices/tree/main/zh/zh_CN/huayan/medium)和同名 `.onnx.json` 放在一起，在工作空间根目录执行以下命令。课程入口使用 0.89 的发音时长系数。

```sh
model="$HOME/.cache/lessonframe/zh_CN-huayan-medium.onnx"
python3 projects/black-hole-video/render.py --model "$model" --audio-only
python3 projects/black-hole-video/render.py --model "$model" --preview
python3 projects/black-hole-video/render.py --model "$model"
```

默认使用系统语音。模型生成时长可能略有波动，超出 195 秒会停止制作，保留原录音供检查。

## 共用素材

七幕共享[几何路径](scenes/paths.py)、[绘图与版式](scenes/visuals.py)和 [M87 图像](assets/m87.jpg)。更换外部图片后需全量重建。图片署名为 EHT Collaboration，见 [ESO 图像页](https://www.eso.org/public/images/eso1907a/)。

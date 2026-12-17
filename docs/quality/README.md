# V0.4 质量检查与修复记录

2026-12-17 · [使用说明](../production.md#质量检查与证据帧) · [测试卡源码](../../tests/fixtures/quality_scene.py) · [复现脚本](../../tests/test_video_quality.py)

**分镜审阅**　第一幕提问 800 ms，转场 1300 ms。第二幕 `meter/read` 从播放 2100 ms 开始，保持 1400 ms。参数 `force_n` 为 4，字幕应在镜头内 100–800 ms 出现。检查点为镜头内 400 ms，即播放 2500 ms。

**实帧检查**　ManimGX 渲染、FFmpeg 编码并解码 640 × 360、30 fps 无声预览。四次播放时长均为 3500 ms，105 帧，目标容差 0 ms。以下是成片第 75 帧（从零计数）。每个异常样例只改变一个输入。最后一行恢复全部正常值，作为三项修复的共同对照。

| 报告 | 证据帧 | 观察与修复 |
| --- | --- | --- |
| [文字越界](text_bounds/quality.json) | ![右侧被裁](text_bounds/quality/frame-000075.png) | 文字中心偏右，右缘达到画宽的 106.7%。改回水平居中。 |
| [读数不符](reading/quality.json) | ![数字与字幕不符](reading/quality/frame-000075.png) | 画面为 7.0 N，参数与字幕均为 4 牛。将显示输入恢复为 4。 |
| [字幕错位](caption_sync/quality.json) | ![此帧缺少字幕](caption_sync/quality/frame-000075.png) | 字幕延至镜头内 650 ms 才出现。恢复到 100 ms，持续 700 ms。 |
| [修复后复查](fixed/quality.json) | ![同一时刻三项均已恢复](fixed/quality/frame-000075.png) | 文字完整，读数 4.0 N，字幕可见。三项通过。 |

四版的独立 SRT 均与各自制作时间轴一致。错位样例靠动作时刻的字幕预期检出。首幕没有设置对象检查点，[首幕实帧](fixed/quality/frame-000012.png)保留为人工检查项。静态测试卡不覆盖运动遮挡和配音听感。

在根目录执行以下命令可重新生成本页引用的报告和 PNG。常规单元测试只写临时目录。

```sh
uv run --with ffmpeg-binaries==1.1.0 --with jsonschema==4.26.0 python -m tests.test_video_quality
```

## 时间轴复核

- 分数课在临时副本中复验旧纯音乐版，20 秒、1200 帧。已有片段指纹过期，重渲染后合成无声版，21.3 秒、1278 帧。第二幕首条字幕从 12.2 秒移到 13.5 秒。再验旧音乐版仍为 20 秒。
- [七幕回归测试](../../tests/test_video_duration.py)使用每幕 211 ms 的黑白交替片段，正文 1477 ms，六次转场 7800 ms，播放 9277 ms。30 fps 得 278 帧，60 fps 得 557 帧。逐幕核对首帧和 48 kHz 采样位置，末幕字幕和语音从 9077 ms 开始。
- [配音测时测试](../../tests/test_video_build.py)中，首句延长后思考镜头仍为 5000 ms。超出播放容差时拒绝制作。轮船课按现行转场计算会播放 187.8 秒，尚未重新编排或重制。

# 检查记录与交付

## 版本

- 2026-12-15 v0.1：首版制作完成。分镜审阅 + 程序化抽帧检查 + 720p 预览 + 1080p60 正式渲染。

## 已完成的制作与检查

| 项 | 结果 |
| --- | --- |
| 工程初始化 | `uv run scripts/video_project.py init black-hole-video`，模板示例已全部替换 |
| 三份 JSON | `check` 与 `export` 通过：7 幕、实测 175083 ms、measured |
| 配音 | 本地 macOS `say` Tingting（语速 150），26 句合成到 `audio/<scene>/<id>.wav`，逐句 `afinfo` 测时 |
| 时间轴 | `timeline.json` 为 measured，`audio_path` 指向工程内文件 |
| 场景代码 | `scenes/black_hole_film.py` 单场景七幕，`scenes/physics.py` 教学级光路近似 |
| 干跑 | `render()` 无视频模式通过，55–62 个 play 无异常 |
| 字幕 | 渲染自动导出 SRT，26 条，与旁白一一对应 |
| 720p 预览 | `previews/preview_720p.mp4`，196 s，8.4 MB，渲染 68 s |
| 程序化审帧 | 每 5–10 秒抽帧统计亮度/橙/黄/蓝像素分布，确认各幕有对应内容（见下） |
| 幕间空帧排查 | 逐帧扫描定位 7 处幕边界黑场（0.2–0.5 s/处），确认为淡出→淡入固有过渡 |

## 审帧结果摘要（720p，t 为全片秒）

- t≈9 s：scene_01 风格化黑洞图像，橙色环 + 暗区（nonbg 0.157，orange 0.098）。
- t≈26 s：scene_02 黑洞 + 事件视界，蓝色壳层（blue 0.008）。
- t≈45–50 s：scene_03 吸积盘旋转（orange 0.081，yellow 0.070）。
- t≈65–70 s：scene_04 弯曲网格与光路（grid 蓝 + 黄色光线）。
- t≈90 s：scene_05 透镜成像（nonbg 0.218）。
- t≈110–140 s：scene_06 多普勒增亮（两侧亮度差）。
- t≈155–180 s：scene_07 模拟与风格化真实图像对照。

## 已知问题与待复核项

1. **幕间黑场**：7 处幕边界各有 0.2–0.5 s 近黑帧（淡出完成到下一幕淡入之间）。科普片可接受；如需消除，需重构为跨幕重叠转场。
2. **物理为教学级近似**：光路偏折由 `physics.py` 几何近似生成，非广义相对论测地线；画面已标注"示意模拟"。升级高精度模式需零测地线积分 + 逆向光线追踪。
3. **EHT 图像为程序化风格化重绘**：未使用受版权的原始图片；画面注明"风格化重绘，非原始数据"。如需并列真实照片，需自行获取合法素材。
4. **多普勒亮度差为定性演示**：未做逐点亮度场计算，用箭头 + 文字 + 静态亮度近似；画面标注"效果加强显示"。
5. **配音为本地合成语音**：Tingting 机器音，非真人配音；`FAL_KEY` 未配置。换真人录音后需重跑 `tools/synth_audio.py` 测时并更新 timeline。
6. **三维遮挡与文字朝向**：程序化统计无法完全判断遮挡关系，建议人工观看 `previews/preview_720p.mp4` 复核 scene_03 侧视切换与 scene_05 成像。
7. **timeline.json 与成片时长的差异**：timeline 合计 175.1 s，成片实测 193.35 s（动画 run_time 与旁白时长不完全一致）。以成片为准；如下次调整，先改场景再重测。成片 193.35 s 落在目标 195 s ± 25 s 容差内。

## 交付物

- 成片：`output/black_hole.mp4`（1920×1080，60 fps，193.35 s，13.7 MB，含音轨）+ `output/black_hole.srt`（26 条字幕）
- 预览：`previews/preview_720p.mp4`
- 源码：`scenes/black_hole_film.py`、`scenes/physics.py`、`render.py`
- 工程文档：`project.json`、`brief.md`、`knowledge.md`、`storyboard.json`、`timeline.json`、`storyboard.md`、`narration.md`
- 工具：`tools/synth_audio.py`（配音测时）、`tools/frame_audit.py`（抽帧统计）

## 复现方法

```sh
cd projects/black-hole-video
~/.local/share/uv/tools/manimgx/bin/python render.py          # 正式成片
~/.local/share/uv/tools/manimgx/bin/python render.py preview  # 720p 预览
python3 tools/synth_audio.py                                  # 重做配音与时间轴
```
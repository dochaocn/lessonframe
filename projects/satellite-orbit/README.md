# 为什么卫星一直在坠落，却掉不下来？

独立 LessonFrame 课程。将 `satellite-orbit/` 放入原工作空间的 `projects/`。从工作空间根目录执行：

```sh
uv run scripts/video_project.py check projects/satellite-orbit
uv run scripts/video_project.py export projects/satellite-orbit
uv run scripts/video_build.py build projects/satellite-orbit --preview --silent
uv run scripts/video_build.py build projects/satellite-orbit --silent
uv run scripts/video_build.py verify projects/satellite-orbit --silent
```

成片位置 `output/silent/satellite-orbit.mp4`，独立字幕 `output/silent/subtitles.srt`。字幕时间、动作时长改 `timeline.json`；分镜改 `storyboard.json`；各幕动画改 `scenes/scene_*.py`。生成的 Markdown 不直接编辑。此版无音轨。

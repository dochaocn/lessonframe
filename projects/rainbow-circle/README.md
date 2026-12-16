# 为什么彩虹其实是一个圆？

独立 LessonFrame 工程，放在工作空间的 `projects/rainbow-circle/` 中。从工作空间根目录执行：

```sh
uv run scripts/video_project.py check projects/rainbow-circle
uv run scripts/video_project.py export projects/rainbow-circle
uv run scripts/video_build.py build projects/rainbow-circle --preview --silent
uv run scripts/video_build.py build projects/rainbow-circle --silent
uv run scripts/video_build.py verify projects/rainbow-circle --silent
```

成片和 SRT 在 `output/silent/`。字幕改 `timeline.json`，分镜改 `storyboard.json`，画面改 `scenes/scene_*.py`。这是无声字幕版，无需配音引擎。科学模型和近似见 `knowledge.md`。

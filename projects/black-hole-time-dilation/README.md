# 为什么黑洞附近的时间会变慢？

这是 LessonFrame 的独立课程目录。把整个 `black-hole-time-dilation/` 放在原工作空间的 `projects/` 下。无需替换已有的黑洞成像课，也无需修改共享脚本。

从工作空间根目录执行：

```sh
uv run scripts/video_project.py check projects/black-hole-time-dilation
uv run scripts/video_project.py export projects/black-hole-time-dilation
uv run scripts/video_build.py build projects/black-hole-time-dilation --preview --silent
uv run scripts/video_build.py build projects/black-hole-time-dilation --silent
uv run scripts/video_build.py verify projects/black-hole-time-dilation --silent
```

成片和独立 SRT 在 `output/silent/`。源课程无配音：分镜 `narration` 和时间轴 `speech` 均为空。使用 `timeline.json` 编辑字幕与时间，使用 `scenes/scene_*.py` 编辑画面，使用 `storyboard.json` 管理分镜。不要直接编辑生成的分镜稿和解说词稿。

例题使用 Schwarzschild 黑洞模型的静止钟。画面仅为教学示意。

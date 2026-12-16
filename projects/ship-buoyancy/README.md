# 为什么万吨轮船不会沉入海底？

独立 LessonFrame 课程，放入工作空间的 `projects/ship-buoyancy/`。从工作空间根目录执行：

```sh
uv run scripts/video_project.py check projects/ship-buoyancy
uv run scripts/video_project.py export projects/ship-buoyancy
uv run scripts/video_build.py build projects/ship-buoyancy --preview --silent
uv run scripts/video_build.py build projects/ship-buoyancy --silent
uv run scripts/video_build.py verify projects/ship-buoyancy --silent
```

改字幕用 `timeline.json`，改分镜用 `storyboard.json`，各幕图形在 `scenes/`。成片和 SRT 位于 `output/silent/`，不需要配音引擎。请勿直接编辑导出的分镜稿。相关依据、假设和复核结果见 `knowledge.md` 与 `review.md`。

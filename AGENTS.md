# 教学视频工作空间

## 开始工作

- 使用中文和用户沟通，课程内容按用户指定的语言编写。先读 [README.md](README.md) 的进度和 [工程协议](docs/video-project.md)，检查磁盘中的实际文件。
- 课程设计、制作、修改和审阅使用项目级 [science-video-creator](.agents/skills/science-video-creator/SKILL.md)。在本工作空间按[本地制作说明](docs/production.md)调用配音、渲染和合成工具。
- 区分维护系统和制作课程。用户只要求改协议、模板或文档时，限定修改范围。已有归档在 `artifacts/`，除非明确要求，跳过该目录，不读写、不纳入 Git。
- `projects/<项目名>/` 保存进行中的工程。课程专用内容留在该工程内，跨课程重复使用的组件和主题才提取到 `components/`、`styles/`。

## 长期架构原则

**本地程序优先、AI 按需介入**。这条原则适用于 LessonFrame 的功能开发、课程制作、局部修改和审阅。

- 先查已有命令、组件和有效产物。能用明确规则完成的计算、转换、批处理和校验交给本地程序。复用已有实现，避免让 AI 逐条重算或重复生成。
- AI 负责理解需求、教学设计、创作、选型和判断。程序报错、证据矛盾或规则无法覆盖时，AI 查明原因、决定如何修复，再用本地程序复验。
- 完整日志、报告和媒体留在本地。先看退出状态、摘要、异常和待复核项，再按需读取相关源码、数据和证据帧。局部修改沿稳定 ID 追踪影响，涉及共享依赖或全片时间变化时扩大检查范围。
- 节省 Token 不能降低验收标准。保留必要的独立核算、知识核查、实帧审阅和试听。未检查的内容明确标为待复核。

## 新建与修改课程

- 所有课程视频每一幕都要在左上角常驻显示 `LF实验室 / DOCHAO`。统一调用 [components.classroom.watermark()](components/classroom.py)，不另加课程专属栏目名。横屏、竖屏、方形及所有声音版本均适用。
- 独立封面按[出图标准](.agents/skills/science-video-creator/references/visual-design.md#6-独立封面出图标准)和[制作说明](docs/production.md#制作独立封面)执行。默认用 Python + ManimGX 直接绘制。仅当用户表示封面不满意或明确要求大模型直接出图时才改用大模型插画。每集只交付 3:4 和 4:3 两张 PNG，画面文字和文件名均用完整片名。视频水印不加到封面。
- 编写课程大纲、旁白或练习前，应用[教学设计规范](.agents/skills/science-video-creator/references/teaching-design.md)，把学习目标、支撑镜头、学生任务和判断依据对应起来。
- 设计分镜、修改画幅或审片时，应用[动画视觉规范](.agents/skills/science-video-creator/references/visual-design.md)。按实际画幅选择布局，并检查动作路径、字幕和关键证据。记录分镜审阅与实帧检查的不同结果。

1. 从需求确定主题、受众、目标、时长、画幅和语言。未指定的非关键选项可自行决定，将影响成片的假设写入 `brief.md`。学科不限，按题材选择证据、演示和练习方式。
2. 新课从根目录运行 `uv run scripts/video_project.py init <项目名>`。它复制含样例的模板。替换所有示例内容，保留稳定 ID。已有项目直接编辑，禁止重建覆盖。
3. 按 [工程协议](docs/video-project.md) 维护三份 JSON。解说词以分镜为准。记录知识依据、适用条件和核算结果到 `knowledge.md`。素材、字幕、配音和画面中的数字必须一致。
4. 先做估算时间轴，录音测时后再标为实测。局部修改时沿场景、镜头、旁白或动作 ID 追踪影响，保留无关片段。改时长后重新导出全片时间，复查相邻镜头。
5. 在根目录运行 `uv run scripts/video_project.py export projects/<项目名>`。校验通过后检查两份生成稿，尤其是停顿、动作顺序、字幕与旁白的对应关系。修改生成稿请回到 JSON 源文件。
6. 制作成片时使用 `uv run scripts/video_build.py voice projects/<项目名>`，按制作时间轴编写独立场景。先用 `build projects/<项目名> --preview` 检查预览，再去掉 `--preview` 正式制作。交付时给出文件路径、已做的检查和未完成项。将重要修改和复核结果记入 `review.md`。
7. 交付正片前确认[视频目录](VIDEOS.md)中有本次正片的可用链接。`build` 和 `compose` 正式制作成功后自动更新目录，预览版不收录。若另行导入、移动或重命名成片，运行 `uv run scripts/video_build.py catalog` 刷新。

## 维护工程协议

- 固定字段服务于通用教学流程。学科数据优先放在场景的 `parameters`。升级协议时同步修改 Schema、模板、文档和测试。旧工程如需迁移，保留原件并记录处理方法。
- 修改模板后运行 `uv run scripts/video_project.py export templates/video-project`，检查导出差异。维护工具时运行 `uv run --with ffmpeg-binaries==1.1.0 --with jsonschema==4.26.0 python -m unittest discover -s tests -v`。
- 里程碑有实际验证结果后再更新 README 的进度。不要把未实现能力写成已经可用的功能。

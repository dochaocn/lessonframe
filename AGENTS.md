# 教学视频工作空间

## 开始工作

- 使用中文和用户沟通，课程内容按用户指定的语言编写。先读 [README.md](README.md) 和 [工程协议](docs/video-project.md)，检查磁盘中的实际文件。
- 课程设计、制作、修改和审阅使用项目级 [science-video-creator](.agents/skills/science-video-creator/SKILL.md)。在本工作空间按[本地制作说明](docs/production.md)调用配音、渲染和合成工具。
- 区分维护系统和制作课程。用户只要求改协议、模板或文档时，限定修改范围。
- `projects/<项目名>/` 保存课程工程。课程专用数据、讲解顺序、布局和编排留在工程内。新素材只要有复用价值，首次制作就提取到 `components/`，可复用主题放入 `styles/`，无需等另一门课使用。

## 长期架构原则

**本地程序优先、AI 按需介入**

- 先查已有命令、组件和有效产物。能用明确规则完成的计算、转换、批处理和校验交给本地程序。复用已有实现，避免让 AI 逐条重算或重复生成。
- AI 负责理解需求、教学设计、创作、选型和判断。程序报错、证据矛盾或规则无法覆盖时，AI 查明原因、决定如何修复，再用本地程序复验。
- 完整日志、报告和媒体留在本地。先看退出状态、摘要、异常和待复核项，再按需读取相关源码、数据和证据帧。局部修改沿稳定 ID 追踪影响，涉及共享依赖或全片时间变化时扩大检查范围。
- 节省 Token 不能降低验收标准。保留必要的独立核算、知识核查、实帧审阅和试听。未检查的内容明确标为待复核。

## 组件选用与入库

- 设计分镜和封面前，把选题拆成对象、环境、动作和标注。按[总索引](components/catalog.json)和[检索范围说明](docs/components.md#按系列和栏目选库)选库。已登记工程用 `uv run scripts/component_catalog.py --project <工程名> --find 关键词`，新选题用 `--series <系列ID> --category <栏目ID>` 替换工程参数。独立选题用 `--domain <领域ID>`。默认只查通用库和所选专业库。跨学科按需追加 `--domain`，零命中可加 `--fallback`，仍缺素材时用 `--all` 查重。对照[图鉴](COMPONENTS.md)、源码与使用条件，依次考虑直接复用、兼容扩展、新建。分镜 `assets` 记录选用的主要组件完整 ID。
- 根据素材本身的用途选择一个[分库](components/catalogs/)，通用对象归 `common`。按[入库流程](docs/components.md#首次制作就入库)补齐实例与图例，同一 ID 不跨库复制。交付前检查本轮新素材，运行 `uv run scripts/component_catalog.py`。正式 `build`、`compose` 自动只读校验。只读审阅和仅做方案时不改组件库。

## 新建与修改课程

- 新课默认制作带字幕、旁白和配乐的版本。按分镜编写解说，使用 Edge TTS 云健（`zh-CN-YunjianNeural`），合成时人声 +1 dB。背景音乐默认用 `music/periodic.mp3`，音量为原曲的 40%。用户指定其他声音方案时按其要求执行。
- 每幕保留 [components.classroom.watermark()](components/classroom.py) 调用。水印显示以该函数为准，当前暂时关闭，勿自行补画。启用时 `LF实验室 / DOCHAO` 常驻左下角字幕区下方，不另加课程专属栏目名。横屏、竖屏、方形及所有声音版本均适用。
- 右上角不加示意、模拟、比例或时间压缩等说明。必要的解释写进旁白和字幕，或直接标在对应图形旁。复用旧场景时同样检查。
- 独立封面按[出图标准](.agents/skills/science-video-creator/references/visual-design.md#6-独立封面出图标准)和[制作说明](docs/production.md#制作独立封面)执行。默认用 Python + ManimGX 直接绘制。仅当用户表示封面不满意或明确要求大模型直接出图时才改用大模型插画。每集只交付 3:4 和 4:3 两张 PNG，画面文字和文件名均用完整片名。视频水印不加到封面。
- 编写课程大纲、旁白或练习前，应用[教学设计规范](.agents/skills/science-video-creator/references/teaching-design.md)，把学习目标、支撑镜头、学生任务和判断依据对应起来。
- 按观众实际要做的事安排问答节奏。过渡性设问直接接演示，简单判断或一步心算读完即答或短停。预览时从提问开始计到答案出现，连同读题、静停、转场和淡入一起检查。遵守用户指定的作答时间，不照搬样例停顿或用静帧凑时长。
- 设计分镜、修改画幅或审片时，应用[动画视觉规范](.agents/skills/science-video-creator/references/visual-design.md)。按实际画幅选择布局，并检查动作路径、字幕和关键证据。记录分镜审阅与实帧检查的不同结果。

1. 从需求确定主题、受众、目标、时长、画幅和语言。未指定的非关键选项可自行决定，将影响成片的假设写入 `brief.md`。学科不限，按题材选择证据、演示和练习方式。
2. 新课从根目录运行 `uv run scripts/video_project.py init <项目名>`。它复制含样例的模板。替换所有示例内容，保留稳定 ID。已有项目直接编辑，禁止重建覆盖。
3. 按 [工程协议](docs/video-project.md) 维护三份 JSON。解说词以分镜为准。记录知识依据、适用条件和核算结果到 `knowledge.md`。素材、字幕、配音和画面中的数字必须一致。
4. 先做估算时间轴，录音测时后再标为实测。局部修改时沿场景、镜头、旁白或动作 ID 追踪影响，保留无关片段。改时长后重新导出全片时间，复查相邻镜头。
5. 在根目录运行 `uv run scripts/video_project.py export projects/<项目名>`。校验通过后检查两份生成稿，尤其是停顿、动作顺序、字幕与旁白的对应关系。修改生成稿请回到 JSON 源文件。
6. 制作成片时使用 `uv run scripts/video_build.py voice projects/<项目名>`，按制作时间轴编写独立场景。先用 `build projects/<项目名> --preview` 检查预览，再去掉 `--preview` 正式制作。交付时给出文件路径、已做的检查和未完成项。`review.md` 只保留对应版本的检查结论和未解决问题。
7. 交付正片前确认[视频目录](VIDEOS.md)中有本次正片的可用链接。`build` 和 `compose` 正式制作成功后自动更新目录，预览版不收录。若另行导入、移动或重命名成片，运行 `uv run scripts/video_build.py catalog` 刷新。

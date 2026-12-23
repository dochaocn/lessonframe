# 教学动画组件

[按栏目选库](#按系列和栏目选库) · [检索与选材](#从选题找到素材) · [编写场景](#在新工程中使用) · [适配画风](#按画风组织场景) · [组件入库](#首次制作就入库) · [预览与复查](#画幅与复查)

在[组件图鉴](../COMPONENTS.md)中查看造型和调用示例。本文命令都在仓库根目录运行。只做方案时，完成选材并记录缺口即可，无需改动组件库。

## 按系列和栏目选库

设计分镜和封面前，先确定检索范围。用 `--scope` 查看实际选中的分库和画风，换成 `--find 关键词` 即可检索。

```sh
# 已登记工程，可传工程名或目录路径
uv run scripts/component_catalog.py --project projects/fractions --scope
uv run scripts/component_catalog.py --project satellite-orbit --find 航天员 失重 --limit 5

# 系列新课，栏目 ID 在所有系列中唯一时可省略 --series
uv run scripts/component_catalog.py --series hundred-thousand-whys --category math --find 分数
uv run scripts/component_catalog.py --category space --art-style 立体插画 --find "为什么月亮不会掉下来？"
uv run scripts/component_catalog.py --category space --find 月亮

# 独立选题，按领域查通用库和专业库
uv run scripts/component_catalog.py --domain optics --find 光路
```

**工程归类**沿用视频目录的规则。`--project` 按目录名匹配系列排期中“制作中”“已成片”的工程，以及栏目中的 `standalone_projects`。跨系列重名时加 `--series`。尚未登记时，改用栏目或领域检索。

**画风筛选**由 `--art-style` 控制，可选 `本地风格` 或 `立体插画`，两者都保留画风通用的组件。`--project` 默认读取工程画风，可显式指定另一画风临时查看。只选栏目或领域时，默认展示全部画风。

### 《十万个为什么》的默认范围

[总索引](../components/catalog.json) 的 `series` 定义检索范围。只给系列时查 `default`，指定栏目后再加入 `categories` 中对应的分库。这个系列的默认库是通用库（`common`），下表只列[各栏目](../series/hundred-thousand-whys/categories.json)追加的专业库。各库的接口数量见[按领域查找](../COMPONENTS.md#按领域查找)。

| 栏目 | 栏目 ID | 追加的专业库 |
| --- | --- | --- |
| 太空篇 | `space` | 天文航天、物理、光学 |
| 自然篇 | `nature` | 自然、物理、光学 |
| 生活篇 | `daily` | 物理、工程、光学、化学 |
| 人体篇 | `body` | 人体、生物、光学 |
| 生物篇 | `life` | 生物、自然 |
| 工程篇 | `engineering` | 工程、物理 |
| 理化篇 | `physics` | 物理、化学、光学 |
| 数学篇 | `math` | 数学 |
| 科技篇 | `digital` | 计算机、工程 |

## 从选题找到素材

先查完整题目，再按主体、环境、动作、标注和封面需求分别检索。结果中会列出命中原因、适用限制、源码、图例和实例路径。

以上面的太空篇为例。用立体插画查完整题目能找到圆轨道弧。不限画风查“月亮”还能找到轮廓地球。两者都能表现地月关系，要画月球本身还需单独选材。

### 结果不合适时如何扩大范围

| 情况 | 做法 |
| --- | --- |
| 已知需要其他领域，或已有结果但不适用 | 追加 `--domain 领域ID`，可重复指定，合并后去重 |
| 希望仅在零命中时扩大范围 | 加 `--fallback` 查其余库，保留画风筛选。跨库结果的 `expanded` 为 `true` |
| 新建前跨领域、跨画风查重 | 用 `--all` 并省略 `--art-style`。此时也不会自动套用工程画风 |

```sh
# 数学篇讲人造卫星，分别演示主动追加和零命中回退
uv run scripts/component_catalog.py --category math --domain astronomy --find 人造卫星
uv run scripts/component_catalog.py --category math --find 人造卫星 --fallback --json

# 全库核对接口
uv run scripts/component_catalog.py --all --find components.astronomy.earth --json --limit 1
```

`--all` 不能与 `--domain` 或 `--fallback` 同用。未指定范围的 `--find` 也会查全部库。关联项 `related` 可跨库，检索时不会自动加载关联库。

### 匹配规则与 JSON 输出

本地检索忽略英文大小写。匹配字段包括完整 ID、接口名、名称、别名、标签、用途、分类、模块名、说明、限制和参数名。用空格或逗号分隔的不同词分别计分，长题目也能命中已登记的中文词。程序不联网，不推断未登记的同义词。

`--find` 配合 `--json` 返回按得分降序排列的数组，同分按完整 ID 排序，无结果时返回 `[]`。每项包含分库 `domain`、回退标记 `expanded`、得分 `score`、命中依据 `matches`、模块 `module`、接口名 `function`、源码路径 `source` 和[索引字段](#索引字段)。`--limit` 限制返回条数。

### 决定复用、扩展还是新建

对照图鉴、源码和使用限制，先确认模型与观察视角，再检查画幅、画风、缩放和可独立运动的部件。

| 选择 | 判断依据 | 下一步 |
| --- | --- | --- |
| 直接复用 | 对象和动作能力都合适 | 在场景中导入公共接口，按镜头设置参数 |
| 兼容扩展 | 主体相同，仅缺少可选能力 | 保留原调用方式和默认效果，复查已有场景与封面 |
| 新建 | 模型不适用或结构差异很大 | 用别名和用途全库查重，再按[入库流程](#首次制作就入库)提取可复用部分 |

在 [`storyboard.json` 的镜头 `assets`](video-project.md#4-分镜协议) 中写主要组件的完整 ID，如 `components.astronomy.earth`。跨库使用原 ID。待创作项先写入画面说明或 `brief.md`，实现并登记后再补 ID。

## 在新工程中使用

### 配置主题和画风

在 [`project.json`](video-project.md#3-项目配置) 中分别设置主题和画风。题材、构图等说明写入 `brief.md`。

| 字段 | 控制内容 | 取值与兼容规则 |
| --- | --- | --- |
| `style` | 课堂组件配色、背景和合成字幕 | `light` 浅底，`dark` 深底。旧工程的其他描述按浅色主题处理。自绘场景可另设背景，字幕仍按主题配色 |
| `art_style` | 物体造型和材质 | `本地风格` 或 `立体插画`，省略时采用本地风格。选择依据见[画风规范](../.agents/skills/science-video-creator/references/art-direction.md#选择画风) |

在场景模块顶层导入 [`components.classroom`](../components/classroom.py) 设置背景，在 `construct` 中按实际画幅计算布局。使用静态绝对导入调用公共源码，不要跨项目导入。图鉴 PNG 仅供挑选。

[渲染器](../scripts/video_renderer.py) 自动设置工作空间导入路径，并提供主题 `VIDEO_STYLE`、画风 `VIDEO_ART_STYLE`、幕 ID `VIDEO_SCENE`、本幕参数 JSON `VIDEO_PARAMETERS` 和制作时间轴路径 `VIDEO_TIMELINE`。

### 组件选择

每幕首次播放动画前调用 `self.add(watermark())`，或在[共用页眉](../projects/satellite-orbit/scenes/visuals.py)中添加一次。水印暂时关闭。启用时，`LF实验室 / DOCHAO` 位于左下角的字幕区下方，颜色跟随主题。公共组件和单集场景都不在右上角添加示意、比例或时间压缩等说明。独立封面不加视频水印。

| 需要 | 接口与约定 | 示例 |
| --- | --- | --- |
| 标题和标注 | `title(value)` 在标题区居中，超宽或过高会报错。`text(value, size=..., color=...)` 用于说明和标注 | [等分纸带](../projects/fractions/scenes/scene_01.py) |
| 公式 | `formula(tex, size=..., color=...)` 返回 `MathTex`。分步推导时每步对应单独动作 | [平衡与代入](../projects/buoyancy-scale/scenes/scene_02.py) |
| 数值变化 | `reading(value, unit, decimals=1)` 固定数值右缘和单位。`change_reading(display, value_at)` 随进度更新，与物体同一次播放 | [水槽上移](../projects/buoyancy-scale/scenes/scene_01.py) |
| 测力计与水槽 | [物理组件](../components/physics.py)的 `force_meter(newtons)` 返回包含外壳和读数的 `VGroup`。`tank(width, depth)` 以初始水面中点为原点 | [浸没演示](../projects/buoyancy-scale/scenes/scene_01.py) |
| 受力箭头 | `force_arrow(origin, direction, newtons, scale, label)` 将非零方向在二维平面内归一化，箭长为力值乘比例尺。同图共用正比例尺，零力省略箭头 | [三力比较](../projects/buoyancy-scale/scenes/scene_02.py) |
| 课堂练习 | `ask_and_hold(shot, heading, question, pause)` 切换题面并结束当前镜头，再按动作、旁白、字幕三轨皆空的思考镜头时长保留题面 | [预测与解释](../templates/predict-explain.md) |

### 按时间轴播放动作

- **串行动作**用 [`Shot`](../components/lesson.py)。以 `shot = Shot(self, shots()["镜头ID"])` 取得镜头。`shot.play("动作ID", *animations)` 自动补齐前面的空隙并采用动作时长。同步动画放在同一次调用中。最后用 `shot.finish()` 补齐镜头，在计时器外不要另加等待。动作重叠或结束时还有未播放的动作都会报错。
- **连续或交错动作**用 [`Motion`](../components/motion.py)。创建 `motion = Motion("镜头ID")`，在同一帧分别调用 `motion.phase("动作ID", 镜头内秒数)`，取得各动作从 0 到 1 的进度。场景负责按这些进度更新对象。

## 按画风组织场景

双画风镜头共用分镜、动作 ID、时间轴、讲解、字幕、测量和水印。场景与封面调用 [`art_style()`](../styles/art.py) 读取本轮画风，制作工具调用 `art_style(project)` 读取工程字典。镜头 `assets` 列出两个分支使用的主要组件。

- **轮廓相同**时共用造型。用 `material_fill(shape, color, shades=[亮色, 固有色, 暗色])` 设置材质。本地风格使用原色，立体插画使用指定色阶，方向按场景坐标传入。见[通用封面](../components/cover.py)。
- **结构不同**时分别构造，向镜头提供一致的锚点和动作进度接口。[舱外轨道](../projects/orbit-motion-study/scenes/scene_01.py)共用轨迹、朝向和动作时间，分别处理角色关节。[舱内松手](../projects/orbit-motion-study/cabin-release/scenes/scene_01.py)从两套造型取得球底和舱底坐标，共用测距线和结论动画。

固定造型的旧场景和自定义封面不会随配置自动换造型。需要切换时先适配相应组件，再重新构建。保留原画面时无需修改。

## 首次制作就入库

可独立使用或调整参数后能服务其他选题的物体、背景、路径、标注、动画与主题，首次制作就收录。例如，宇航员可旋转的手臂属于人物组件，本集第几秒松手、题面、坐标编排和专用推导留在课程工程内。

### 登记组件和图例

1. 用 `--all` 查重后，将**公共组件放在 `components/`，公共主题放在 `styles/`**。内部辅助函数以下划线开头。在本课导入公共接口并更新镜头 `assets`。
2. 按素材用途选择[一个分库](../components/catalogs/)，在 JSON 数组中增加记录。**每个公开接口全库只登记一次**。通用图元、课件和工具归 `common`。例如黑洞课的时钟归通用库，吸积盘归天文航天库。
3. 为可视对象在 [`SAMPLES`](../scripts/component_samples.py) 中登记返回可缩放对象的工厂。样例键以英文小写字母开头，后续可用小写字母、数字和下划线。渲染器用 `SAMPLE_NAME` 选择工厂。多个接口可共用一张组合图。
4. 完成[同步与校验](#同步与校验)后，打开新增或重绘的图，核对形状、文字和用途。提交时一并保留源码、分库记录、图鉴和图例。

### 索引字段

可参照[天文航天库](../components/catalogs/astronomy.json)的 `components.astronomy.earth`。名称和别名描述地球本身，“月球”只作为相关标签。下表中的路径均相对仓库根目录。

| 字段 | 填写规则 |
| --- | --- |
| `id` | 唯一的 Python 完整名，以 `components.` 或 `styles.` 开头 |
| `name`、`category`、`description` | 中文名称、素材分类、返回对象或可调能力。`category` 表示画面类别，与系列栏目 ID 分开维护 |
| `aliases`、`tags`、`use_cases`、`limitations` | 依次为别名、关联概念、典型选题和限制。各数组内字符串非空且不重复，只有 `aliases` 可为 `[]` |
| `art_styles` | 可选。画风通用时省略，专用时填适用画风数组，如 `["立体插画"]`。`[]` 留给试验素材，按画风筛选时排除 |
| `related` | 其他接口的完整 ID 数组，可跨库，不重复、不含自身，可为 `[]` |
| `preview` | `docs/components/<样例键>.png`。没有静态画面的工具填 `null` |
| `example` | 实际存在的工程用例或参考实现文件路径 |
| `parameters` | 新增时可省略，同步时从源码提取参数名。默认值、关键字传参和返回顺序以源码为准 |

### 同步与校验

只选符合本次改动的同步命令，最后运行只读检查。`--write` 已包含同步，不必再执行 `--sync`。

```sh
# 新增或改动画面，按样例键重绘。--only 可重复，省略时重绘全部
uv run scripts/component_catalog.py --write --only earth --only shaded_earth

# 只改文字、参数名或新增无图工具，保留现有 PNG
uv run scripts/component_catalog.py --sync

# 只读检查，发现不一致时返回非零退出码
uv run scripts/component_catalog.py
```

两种同步命令都会更新各分库的参数名，并替换[图鉴索引](../COMPONENTS.md#组件索引)中两条 `component-index` 标记之间的内容。手写导览保持原样，尚未展示的图自动加入补充图例。

只读检查覆盖总索引、分库、系列栏目、公共模块的顶层公开函数与类、参数名、重复 ID、关联项、图例、图鉴和实例路径。正式 `build` 和 `compose` 还会核对当前分镜 `assets` 中以 `components.` 或 `styles.` 开头的 ID。预览不触发这项全库检查，单独交付预览或封面时也要手动检查。详见[制作流程](production.md#组件检查)。

### 新增领域或系列

向已有分库添加组件时无需改动[总索引](../components/catalog.json)。新增领域或系列时按以下规则更新总索引。

- **新增领域**时，在 `domains` 登记中文名 `name` 和 `file` 路径 `catalogs/<领域ID>.json`，在 `components/catalogs/` 创建对应的 JSON 数组。
- **新增系列**时，在 `series` 下以系列目录名为键，配置 `default` 和 `categories`。默认列表必须包含 `common`。栏目键与该系列 `categories.json` 中的 ID 一一对应，无附加库的栏目填 `[]`。

调整后用 `--scope` 核对范围，再运行全库只读检查。

## 画幅与复查

[`layout_for(width, height)`](../styles/classroom.py) 返回左右边距和标题、演示、字幕区间。纵向比例从上向下量，场景坐标为 `(.5 - 比例) * m.config.frame_height`。标题和合成字幕会随画幅调整，演示区由场景作者排版。

以下命令分别构建横屏和竖屏样片，刷新对应工程的 `previews/` 目录。

```sh
uv run scripts/video_build.py build projects/fractions --preview
uv run scripts/video_build.py build projects/buoyancy-scale --preview
```

交付前按[视觉规范](../.agents/skills/science-video-creator/references/visual-design.md)复查实际画面，静态图例只能帮助选材。

- 按目标画幅预览，核对**水印、标题、图形和两行字幕**的实际边缘。长字幕按语义拆分。
- 制作**方形画幅**时，将 `video.width` 与 `video.height` 设为相同值。检查演示区（画高的 21%–74%）与字幕区（77%–93%）是否留足间隔。
- 检查**动作与读数**是否同步，核对运动路径、受力箭头的方向和长度，以及读数从一位整数变为两位时单位的位置。
- 复核新增的场景辅助函数和封面素材是否需要入库。修改**共享实现**后，复查受影响的场景和封面。

`compose` 会跟踪场景和同目录共用 Python 文件中的静态绝对导入，包括间接引用的 `components.*` 和 `styles.*`。公共模块之间也使用绝对导入。动态加载、相对导入和外部素材无法自动追踪。修改这些依赖或切换主题、画风后，重新执行完整 `build`。局部更新见[调整时间与修改单幕](production.md#调整时间与修改单幕)。

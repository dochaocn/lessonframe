# 教学动画组件

[图鉴与调用示例](../COMPONENTS.md) · [结构化索引](../components/catalog.json) · [制作流程](production.md) · [预测与解释模板](../templates/predict-explain.md)

## 按系列和栏目选库

[总索引](../components/catalog.json) 登记领域文件和各系列的检索范围。[分库](../components/catalogs/) 各自维护素材记录。检索只读取选中的分库，每个接口在全库只保存一次。系列、栏目决定先去哪查，素材归属取决于它能画什么。例如，黑洞课用过的时钟归通用库，吸积盘归天文航天库。

```sh
# 已登记工程沿用视频目录的归类，可传目录名或路径
uv run scripts/component_catalog.py --project projects/fractions --scope
uv run scripts/component_catalog.py --project satellite-orbit --find 航天员 失重 --limit 5

# 新课用系列与栏目 ID。在所有系列中唯一的栏目 ID 可以省略系列参数
uv run scripts/component_catalog.py --series hundred-thousand-whys --category math --find 分数
uv run scripts/component_catalog.py --category space --find "为什么月亮不会掉下来？"

# 数学篇需要卫星时，主动加查天文库，或仅在零命中时回退到其余库
uv run scripts/component_catalog.py --category math --domain astronomy --find 人造卫星
uv run scripts/component_catalog.py --category math --find 人造卫星 --fallback --json

# 未归类的独立作品可以按领域查询。新建前可全库查重
uv run scripts/component_catalog.py --domain optics --find 光路
uv run scripts/component_catalog.py --all --find components.astronomy.earth --json --limit 1
```

- `--scope` 显示实际选择的库。只给 `--series` 时使用该系列的 `default`。有栏目时再加上 `categories` 下的指定列表。`--project` 根据系列排期中制作中、已成片的工程和 `standalone_projects` 归类。遇到重名可加 `--series`，未登记时改用 `--category` 或 `--domain`。
- `--domain` 可重复，合并后去重。单独指定时包含通用库。默认不跨范围。加 `--fallback` 仅在原范围零命中时检索其余库，返回项带 `expanded: true`。若已有命中但不适用，主动追加领域或用 `--all`。兼容旧命令，无范围参数的 `--find` 仍查全部库。
- 关联 ID 可跨库，不会自动加载被引用库。选用跨库组件时按原完整 ID 引用，不复制源码或索引记录。

### 《十万个为什么》的默认范围

所有栏目均含通用库。下表列出[各栏目](../series/hundred-thousand-whys/categories.json)追加的专业库。当前空库为未来新增素材预留，数量见[按领域查找](../COMPONENTS.md#按领域查找)。

| 栏目 | ID | 追加的专业库 |
|---|---|---|
| 太空篇 | `space` | 天文航天、物理、光学 |
| 自然篇 | `nature` | 自然、物理、光学 |
| 生活篇 | `daily` | 物理、工程、光学、化学 |
| 人体篇 | `body` | 人体、生物、光学 |
| 生物篇 | `life` | 生物、自然 |
| 工程篇 | `engineering` | 工程、物理 |
| 理化篇 | `physics` | 物理、化学、光学 |
| 数学篇 | `math` | 数学 |
| 科技篇 | `digital` | 计算机、工程 |

新增领域时，在总索引 `domains` 登记中文名 `name` 和 `file` 路径 `catalogs/<领域ID>.json`，创建对应 JSON 数组。新增系列时按目录名在 `series` 下登记 `default` 与 `categories`，默认列表必须包含 `common`。栏目键与该系列 `categories.json` 中的 ID 一致，没有附加库的栏目填 `[]`。调整范围后核对 `--scope` 并运行全库校验。

## 从选题找到素材

先按选题查一遍，再把镜头拆成主体、环境、运动、标注与封面需求分别查。

本地检索按完整 ID、接口名、中文名、别名、标签、用途、分类和说明匹配，忽略英文大小写。空格或逗号分隔的多个词分别计分，命中越多通常越靠前。长题目可以命中其中已登记的中文词。结果显示匹配依据、适用条件、源码、预览和实例路径。`--json` 返回按分数排序的数组，包含所属领域 `domain`、回退标记 `expanded`、参数名、关联项和命中原因，无结果时返回 `[]`。不联网，也不自动推断未登记的同义词。

例如查月亮能找到地球和绕地圆弧。它们适合画地月关系，月球本身仍需单独选材。判断时先确认模型和观察视角，再看画幅、风格、缩放、可独立运动的部件与改动成本。

| 决定 | 条件与做法 |
|---|---|
| 直接复用 | 对象和运动能力都合适。用静态绝对导入，按镜头设置参数 |
| 兼容扩展 | 主体相同，仅缺可选能力。保留现有调用及默认效果，复查原有实例 |
| 新建 | 旧模型不适用或结构差异很大。先按别名和用途排除重复，再决定哪些部分独立入库 |

在分镜 `assets` 中写主要组件的完整 ID，如 `components.astronomy.earth`。图例 PNG 只供挑选，场景调用源码。不要跨项目导入。只交方案时记录选型与待创作项，无需提前实现组件。

## 首次制作就入库

能在别的镜头独立使用，或只需改变参数就能服务另一选题的物体、背景、路径、标注、动画与主题，首次制作就收录。比如可旋转的宇航员手臂属于人物组件，本集第几秒松手、题面、坐标编排与专用推导留在工程内。交付前检查本次新增的场景辅助函数和封面素材，判断是否漏收。

1. 在 `components/` 合适的模块实现组件，公共主题放入 `styles/`。内部辅助函数使用下划线前缀。在本课导入公共接口，更新相应镜头的 `assets`。若修改了共享实现，检查受影响的场景和封面。
2. 先用 `--all` 查重，再在[对应的一个分库](../components/catalogs/)数组中增加记录。通用图元、课件和辅助工具归 `common`。可复制相近记录后改写。以 `components.astronomy.earth` 为例，名称和别名描述物体本身，月球只作为相关标签，避免误认。每个公开接口只登记一次。
3. 对可视对象，在 [SAMPLES](../scripts/component_samples.py) 登记返回可缩放对象的工厂，键使用小写字母开头的英文标识符。组合图可以被多个接口引用。渲染器使用 `SAMPLE_NAME` 选择工厂。只改文字或新增无图工具时无需渲染。
4. 运行对应命令，同步后打开新图核对形状、文字和用途。提交时一并保留源码、索引、图鉴和图例。动作路径、时间和实际画幅另看课程预览。

```sh
# 按样例键重绘并同步，可重复指定 --only。省略 --only 重绘全部。
uv run scripts/component_catalog.py --write --only earth --only shaded_earth

# 仅更新参数名和 Markdown 索引，保留手写导览与 PNG
uv run scripts/component_catalog.py --sync

# 只读检查，发现不一致时返回非零退出码
uv run scripts/component_catalog.py
```

| 索引字段 | 维护方式 |
|---|---|
| `id` | 唯一的 Python 完整名。模块与函数或类名由它拆分，检索结果另提供 `module`、`function` 和 `source` |
| `name`、`category`、`description` | 中文名称、素材分类、返回对象或可调能力。`category` 描述画面类别，与系列栏目 ID 分开维护 |
| `aliases`、`tags`、`use_cases`、`limitations` | 字符串数组，分别写同义词、关联概念、典型选题和限制。别名可以为空数组 |
| `related` | 相关组件的完整 ID 数组，允许为空 |
| `preview`、`example` | 图例路径 `docs/components/<样例键>.png` 和实际工程用例或参考实现路径，均相对仓库根目录。没有静态画面的工具将 `preview` 设为 `null` |
| `parameters` | 同步时从源码提取的参数名数组，新增时可以省略。默认值、关键字传参和返回顺序以源码为准 |

`--sync` 和 `--write` 会更新各分库的参数名。在图鉴中只替换 [COMPONENTS.md](../COMPONENTS.md#组件索引) 中两条 `component-index` 标记之间的内容。手写导览中还没有展示的图会自动加入补充图例。

正式 `build` 和 `compose` 会检查总索引、分库文件、各系列栏目和所有公共模块顶层公开函数、类及参数名，核对跨库重复 ID、关联项、图例、实例路径和分镜中的公共 ID。检查失败时先修复再制作。预览允许试画。工具无法判断项目私有素材的复用价值，也不能仅凭静态检查确认图例画面和实际教学含义一致，这两项由制作者复核。

## 在新工程中使用

在 `project.json` 将 `style` 写成 `light`（浅底）或 `dark`（深底），把题材、构图等文字说明留在 `brief.md`。原协议仍接受自由描述，公共组件对其他值采用浅色主题。自绘场景可自行选择背景，合成字幕沿用所选主题。改主题后重新执行完整构建。

在场景模块顶层导入 [classroom](../components/classroom.py)，它按本轮主题设置背景。布局计算放在 `construct` 里，这时才能取得实际画幅。由 `video_build.py` 调用 ManimGX 时自动提供工作空间导入路径、`VIDEO_STYLE`、本幕 JSON 参数 `VIDEO_PARAMETERS`、`VIDEO_SCENE` 和制作时间轴路径 `VIDEO_TIMELINE`。用完整工程试跑时，从根目录执行以下命令。

```sh
uv run scripts/video_build.py build projects/fractions --preview
uv run scripts/video_build.py build projects/buoyancy-scale --preview
```

## 组件选择

| 需要 | 接口与约定 | 使用位置 |
| --- | --- | --- |
| 固定水印 | 每幕在首次播放动画前调用 `self.add(watermark())`，或在共用页眉里添加一次。左上角固定显示 `LF实验室 / DOCHAO`，颜色跟随主题 | [公共组件](../components/classroom.py) · [卫星课页眉](../projects/satellite-orbit/scenes/visuals.py) |
| 标题和说明 | `title(value)` 在标题区居中，超宽或过高会报错。`text(value, size=..., color=...)` 用于说明和标注 | [等分纸带](../projects/fractions/scenes/scene_01.py) |
| 公式 | `formula(tex, size=..., color=...)` 返回 MathTex。分步推导时每一步对应单独动作 | [平衡与代入](../projects/buoyancy-scale/scenes/scene_02.py) |
| 数值变化 | `reading(value, unit, decimals=1)` 将数值右缘与单位固定。`change_reading(display, value_at)` 使用进度函数更新读数，和对应物体同一次播放 | [水槽上移](../projects/buoyancy-scale/scenes/scene_01.py) |
| 物理演示 | [physics](../components/physics.py) 的 `force_meter(newtons)` 返回外壳与读数，`tank(width, depth)` 原点为初始水面中心，移动时按位移量平移 | [测力计](../projects/buoyancy-scale/scenes/scene_01.py) |
| 受力箭头 | `force_arrow(origin, direction, newtons, scale, label)` 在二维平面内归一化方向，长度为力值乘比例尺。同图共用比例尺，零力省略箭头 | [三力比较](../projects/buoyancy-scale/scenes/scene_02.py) |
| 课堂练习 | `ask_and_hold(shot, heading, question, pause)` 播放题面切换，等待当前镜头结束，再按空轨镜头时长保留题面 | [预测与解释](../templates/predict-explain.md) |

[镜头计时](../components/lesson.py) 使用 `shot = Shot(self, shots()["镜头ID"])`。每次 `shot.play("动作ID", *animations)` 自动补齐前面的空隙并采用对应时长，最后 `shot.finish()` 补齐镜头。同步动画可放在同一次调用。此辅助类适合串行动作，遇到未播放或重叠动作会拒绝继续。不同 ID 需要交错时按协议在场景中自行编排。不要在计时器之外另加等待。

## 画幅与复查

[主题与布局](../styles/classroom.py) 的 `layout_for(width, height)` 给出左右边距和标题、演示、字幕各区间，取值见[视觉规范](../.agents/skills/science-video-creator/references/visual-design.md)。纵向比例从上向下量，换算到场景坐标为 `(.5 - 比例) * m.config.frame_height`。文字和图形要检查实际边缘。标题与合成字幕会随画幅调整，演示区仍由场景作者排版。长字幕按语义拆分，检查两行字幕的真实边界。

`compose` 跟踪场景及同目录共用文件的静态绝对导入，包括间接引用的 `components.*` 和 `styles.*`。公共模块之间也使用绝对导入。动态加载、相对导入和外部素材没有自动追踪，修改后请完整重建。局部更新步骤见[本地制作](production.md)。

在项目根目录运行以下命令，检查方形画幅。预览图写入系统分配的临时目录，最后一行打印图片位置。

```sh
preview_dir="$(mktemp -d)" &&
  PYTHONPATH=. VIDEO_STYLE=dark manimgx inspect tests/fixtures/classroom_probe.py -o "$preview_dir/classroom-probe.png" &&
  printf '%s\n' "$preview_dir/classroom-probe.png"
```

该样例覆盖超宽标题拒绝、方向与箭长、读数从一位整数跨到两位时的单位位置。它不包含字幕合成。

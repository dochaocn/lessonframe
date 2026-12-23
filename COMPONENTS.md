# LessonFrame · 可视化组件目录

[地球与轨道](#地球与轨道) · [空间站与人物](#空间站与人物) · [黑洞与时钟](#黑洞与时钟) · [天空与光路](#天空与光路) · [船与浮力](#船与浮力) · [数学与标注](#数学与标注) · [课堂与封面](#课堂与封面) · [组件索引](#组件索引) · [维护](#维护)

先[按系列和栏目选库](docs/components.md#按系列和栏目选库)，例如 `uv run scripts/component_catalog.py --category physics --find 浮力 排水量`。已登记工程可用 `--project 工程名`，跨领域可追加 `--domain`。参见[分库列表](#按领域查找)与[总索引](components/catalog.json)。加 `--json` 可查看参数、命中理由和关联项。也可以先按图选对象，再从小节标题下的源码链接找函数。每组图下都有调用示例，组合图的完整写法见[渲染样例](scripts/component_samples.py)。这些 PNG 由 ManimGX 直接绘制，各图单独缩放，不能跨图比较大小。

在新课的场景文件顶部导入组件，在 `construct` 内创建对象。默认原点为画面中心，向右、向上为正，角度用弧度。每幕只调用一次水印组件，已有页眉调用时直接沿用。

```python
from components.astronomy import earth, satellite, circle_arc
from components.classroom import watermark

# 在 construct 内，轨迹从地球正上方开始
self.add(watermark(), earth(0, 0, 1.35), circle_arc(0, 0, 2, 1.57), satellite(0, 2))
```

## 地球与轨道

[components.astronomy](components/astronomy.py)　·　[卫星轨道](projects/satellite-orbit/scenes/scene_03.py)　·　[失重](projects/orbital-weightlessness/scenes/scene_02.py)　·　[抬轨](projects/station-reboost/scenes/scene_02.py)

| 地球 · 轮廓 | 地球 · 云层 | 星空 · 留白 |
|:---:|:---:|:---:|
| ![轮廓地球](docs/components/earth.png) | ![分层地球](docs/components/shaded_earth.png) | ![星空](docs/components/stars.png) |
| `earth(0, 0, 1.8)` | `shaded_earth(0, 0, 1.8)` | `stars(cover=True, size=5)` |
| **卫星 · 远景** | **卫星 · 特写** | **同高度发射** |
| ![远景卫星](docs/components/satellite.png) | ![特写卫星](docs/components/detailed_satellite.png) | ![三条轨迹](docs/components/launch.png) |
| `satellite(0, 0, s=2)` | `detailed_satellite()` | `launch(0, 0, 1.55, 2.04, .9, "#FF815F")` |

- 两款地球共用 `(x, y, r)`，半径不含外晕。陆地为示意轮廓。远景卫星可调缩放 `s` 和翼板描边色 `c`，特写卫星以机身为旋转基准，见[封面实例](projects/satellite-orbit/cover.py)。
- `blank_stars()` 铺演示区，`stars()` 和 `rim_stars()` 留出中心，可传 `seed` 固定星位。图例用 size 放大星点。星场按横屏设计，换画幅时重新检查边缘。
- `circle_arc(cx, cy, r, phi)` 从正上方顺时针画弧。`path, end = launch(cx, cy, R, r0, f, c)` 用地球半径、初始地心距、圆轨道速比和颜色生成轨迹及末点。适用水平发射、无阻力、`0 < f ≤ 1`。曲线用于展示路径，沿曲线匀速播放不能表示真实速度。

## 空间站与人物

[components.astronomy](components/astronomy.py) · [components.cabin](components/cabin.py)　·　[舱内松手](projects/orbital-weightlessness/scenes/scene_01.py)　·　[空间站特写](projects/station-reboost/scenes/scene_03.py)

| 空间站 · 远景 | 空间站 · 特写 | 舱内组合 |
|:---:|:---:|:---:|
| ![远景空间站](docs/components/small_station.png) | ![近景空间站](docs/components/station.png) | ![舱内组合](docs/components/inside.png) |
| `small_station(0, 0)` | `station(0, 0, k=1, tilt=.24)` | `inside(released=False)` |
| **宇航员** | **舷窗** | **小球** |
| ![宇航员](docs/components/astronaut.png) | ![舷窗](docs/components/window.png) | ![小球](docs/components/ball.png) |
| `astronaut(standing=False)` | `window(0, 0)` | `ball(0, 0, r=.285)` |

- 两款空间站从 `astronomy` 导入，特写版可调缩放 `k` 和倾角 `tilt`。其余从 `cabin` 导入。`cabin()` 单独返回舱体，`FLOOR` 是舱底纵坐标。
- `body, arm, pivot = astronaut()` 后用 `arm.rotate(-.95, about_point=pivot)` 绕肩转动。`room, body, arm, ball_obj, pivot = inside()` 的最后一项是坐标，只把前四项加到画面。

## 黑洞与时钟

[components.black_hole](components/black_hole.py)　·　[吸积盘演示](projects/black-hole-video/scenes/scene_03.py)　·　[双钟比较](projects/black-hole-time-dilation/scenes/scene_02.py)

| 黑洞图标 | 吸积盘 · 方向增亮 | 时钟 |
|:---:|:---:|:---:|
| ![黑洞](docs/components/hole.png) | ![吸积盘](docs/components/disk.png) | ![时钟](docs/components/clock.png) |
| `hole(0, 0, scale=1)` | `disk(.42, asym=True)` | `clock(0, 0, "#5EEAD4")` |

`disk` 的 `tilt` 为投影高度系数，`asym` 控制示意增亮。可拆用中心圆 `cyl`、投影弧 `orbit` 和轨迹点 `path_piece(path, t)`，其中 `t` 在 0 到 1 之间。图形不代表观测照片或精确光线追踪。`face, hand = clock(x, y, c, r=.84)` 可单独绕表心转动指针。

## 天空与光路

[components.optics](components/optics.py)　·　[水滴剖面](projects/rainbow-circle/scenes/scene_02.py)　·　[地平线对比](projects/rainbow-circle/scenes/scene_05.py)

| 完整彩虹 | 地平线遮挡 | 水滴光路 |
|:---:|:---:|:---:|
| ![完整彩虹](docs/components/rainbow.png) | ![地面观测](docs/components/sky.png) | ![主虹光路](docs/components/ray.png) |
| `rainbow(0, 0, 1.42, gap=.07)` | `rainbow(.55, -.68, 2.1, horizon=-.68)` | `ray(1.333)` |

`sky(x, y, w, h)` 以中心定位，`ground(x, y, w, h)` 以地面上缘定位。配合 `sun(x, y, r)`、`eye(x, y, s)` 和 `arc` 示意视线。七条色带的间距为 `gap`，最内圈半径应为正。`ray(n)` 返回单位圆截面上的入射点、反射点、出射点和出射方向，折射率范围为 `1 < n < 2`，用 `drawing.polyline` 连接。

## 船与浮力

[components.buoyancy](components/buoyancy.py) · [components.physics](components/physics.py)　·　[空心船体](projects/ship-buoyancy/scenes/scene_05.py)　·　[测量](projects/buoyancy-scale/scenes/scene_01.py)　·　[受力](projects/buoyancy-scale/scenes/scene_02.py)

| 轮船与水面 | 铁块与集装箱 | 空心船与排水区域 |
|:---:|:---:|:---:|
| ![轮船](docs/components/ship.png) | ![铁块和集装箱](docs/components/cargo.png) | ![排水区域](docs/components/shell.png) |
| `ship(0, 0, s=1)` | `block(-.8, 0)` · `cargo(.7, 0, 1.65)` | `shell(0, 0)` · `displacement(0, 0, -.57)` |
| **刻度水槽** | **数字测力计** | **等比例受力箭头** |
| ![水槽](docs/components/tank.png) | ![测力计](docs/components/force_meter.png) | ![受力箭头](docs/components/force_arrow.png) |
| `tank(4, 2.5)` | `force_meter(6)` | `force_arrow([0,0,0], [0,1], 4, .33, "浮力")` |

- 上排来自 `buoyancy`。`water(x, y, w, h)` 的 y 为水面，`ship` 的 y 为甲板。船壳与排水区域共用 `x, y, w, h`，水线 `wl` 高于船底且不高于船舷。
- 下排来自 `physics`。水槽原点在水面中点，测力计的第二个子对象是可变读数。受力箭头依次传入起点、方向、牛顿数、比例尺、标签，同图共用比例尺，零力省略。

## 数学与标注

[components.curves](components/curves.py)　·　[黑洞光路](projects/black-hole-video/scenes/visuals.py)　·　[轨道对照](projects/station-reboost/scenes/scene_02.py)

| 贝塞尔曲线与控制点 | 参数曲线 | 虚线轨迹 |
|:---:|:---:|:---:|
| ![贝塞尔曲线](docs/components/bezier.png) | ![参数曲线](docs/components/parametric.png) | ![虚线轨迹](docs/components/dashed_path.png) |
| `bezier(points, n=72)` | `parametric(fn, w=4, n=180)` | `dashed_path(fn, n=32, fraction=.58)` |

`bezier` 返回采样点，传给 `drawing.polyline(points, c)` 绘制。后两者直接返回图形，`fn(t)` 在 0 到 1 上返回二维坐标，可用 `c` 定色。虚线按参数等分，`fraction` 是每段可见比例。示意曲线用于表达路径，物理演示仍需单独核算位置与时间。


[components.fractions](components/fractions.py) · [components.classroom](components/classroom.py) · [components.drawing](components/drawing.py)　·　[分数比较](projects/fractions/scenes/paper.py)　·　[距离标记](projects/orbital-weightlessness/scenes/scene_03.py)

| 等分纸带 | 数值与单位 | 辅助线与间距 |
|:---:|:---:|:---:|
| ![等分纸带](docs/components/strip.png) | ![读数](docs/components/reading.png) | ![辅助线](docs/components/drawing.png) |
| `strip(0, 0, 4, selected=1)` | `reading(12.5, "cm")` | `bracket(2.4, -.9, .97)` |

- `base, cuts, fill = strip(x, y, parts, selected, width=9.6, height=1.03)`。按底条、色块、分隔线顺序叠放可看清多份选区。`change_reading(display, lambda t: 9+3*t)` 接收 0 到 1 的动画进度，单位保持固定。
- `drawing` 提供坐标 `p`、点 `dot`、圆盘 `disc`、圆环 `ring`、线段 `line`、虚线 `dash`、折线 `polyline`、箭头 `arrow`、括线 `bracket`，以及 `poly`、`rect`、`bar`、`plate` 和 `panel`。线段端点用二维数对，`p(x, y)` 转为场景三维坐标。

## 课堂与封面

[components.classroom](components/classroom.py) · [components.lesson](components/lesson.py) · [components.cover](components/cover.py) · [styles.classroom](styles/classroom.py)　·　[预测与解释](templates/predict-explain.md)　·　[定制封面](projects/station-reboost/cover.py)

| 标题与公式 | 练习题面 | 封面图标与标题 |
|:---:|:---:|:---:|
| ![标题与公式](docs/components/classroom.png) | ![题面](docs/components/question.png) | ![封面元素](docs/components/cover.png) |
| `formula("F = G - T")` | `text("哪一块更大？")` | `heading("轨道", 4, 1.6)` |

用 `title` 检查标题边界，`watermark()` 当前返回空组，启用后水印位于左下角的字幕区下方。主题由 `theme_for` 选择，`layout_for` 提供横、竖、方形安全区。`CourseCover` 支持自定义双画幅封面，用 `self.add_title(project["title"], w, h)` 自动按画幅排片名。`wrap_title`、`heading`、`frames` 负责断行、缩放和图标。

计时和停顿参见[可运行的分纸练习](projects/fractions/scenes/scene_01.py)。用 `Shot(self, shots()[镜头ID])` 创建计时器，按动作 ID 调用 `play`，最后 `finish()`。提问可用 `ask_and_hold`，已有题面时直接用 `hold_question`。静态图例只示意构图，停顿时长和运动路径需看预览视频。

## 组件索引

<!-- component-index:start -->

### 按领域查找

| 分库 | 接口数 | 检索参数 |
|---|---:|---|
| [通用](components/catalogs/common.json) | 42 | `--domain common` |
| [天文航天](components/catalogs/astronomy.json) | 43 | `--domain astronomy` |
| [物理](components/catalogs/physics.json) | 7 | `--domain physics` |
| [光学](components/catalogs/optics.json) | 9 | `--domain optics` |
| [数学](components/catalogs/mathematics.json) | 4 | `--domain mathematics` |
| [工程](components/catalogs/engineering.json) | 2 | `--domain engineering` |
| [自然](components/catalogs/nature.json) | 0 | `--domain nature` |
| [人体](components/catalogs/anatomy.json) | 0 | `--domain anatomy` |
| [生物](components/catalogs/biology.json) | 0 | `--domain biology` |
| [化学](components/catalogs/chemistry.json) | 0 | `--domain chemistry` |
| [计算机](components/catalogs/computing.json) | 0 | `--domain computing` |

### 补充图例

| 轨迹标记点 | 圆角板、多边形、矩形 | 课堂水印 |
|:---:|:---:|:---:|
| ![轨迹标记点](docs/components/path_piece.png) | ![圆角板、多边形、矩形](docs/components/shapes.png) | ![课堂水印](docs/components/watermark.png) |

| 演示区星空 | 边缘星空 | 圆轨道弧 |
|:---:|:---:|:---:|
| ![演示区星空](docs/components/blank_stars.png) | ![边缘星空](docs/components/rim_stars.png) | ![圆轨道弧](docs/components/circle_arc.png) |

| 浮雕地球、分层云带 | 渐变太阳翼空间站 | 舱外宇航员 |
|:---:|:---:|:---:|
| ![浮雕地球、分层云带](docs/components/relief_earth.png) | ![渐变太阳翼空间站](docs/components/winged_lab.png) | ![舱外宇航员](docs/components/eva_suit.png) |

| 渐变实验舱 | 高光金球 | 朝上托球手套 |
|:---:|:---:|:---:|
| ![渐变实验舱](docs/components/lab_shell.png) | ![高光金球](docs/components/gold_ball.png) | ![朝上托球手套](docs/components/open_glove.png) |

| 扁平矢量实验舱 | 双色金球 | 扁平矢量托球手套 |
|:---:|:---:|:---:|
| ![扁平矢量实验舱](docs/components/flat_capsule.png) | ![双色金球](docs/components/flat_amber_ball.png) | ![扁平矢量托球手套](docs/components/flat_palm.png) |

| 相位立体月球 | 粒化光球与太阳黑子 | 带侧光的行星球面 |
|:---:|:---:|:---:|
| ![相位立体月球](docs/components/lunar_globe.png) | ![粒化光球与太阳黑子](docs/components/photosphere.png) | ![带侧光的行星球面](docs/components/planet_surface.png) |

| 透视旋涡星系 | 彗星离子尾与尘埃尾 | 带隔热盾的返回舱 |
|:---:|:---:|:---:|
| ![透视旋涡星系](docs/components/spiral_galaxy.png) | ![彗星离子尾与尘埃尾](docs/components/tail_bundle.png) | ![带隔热盾的返回舱](docs/components/capsule.png) |

| 带光晕的星点 | 撞击坑剖面 | 观察者眼睛 |
|:---:|:---:|:---:|
| ![带光晕的星点](docs/components/star_point.png) | ![撞击坑剖面](docs/components/crater_profile.png) | ![观察者眼睛](docs/components/eye.png) |

| 行星落日 | 可见光谱带 |
|:---:|:---:|
| ![行星落日](docs/components/twilight.png) | ![可见光谱带](docs/components/visible_band.png) |

### 公开接口

共 107 个接口。点名称看图例，点模块名查默认值和调用方式。

#### 通用 · [components.black_hole](components/black_hole.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [轨迹标记点](docs/components/path_piece.png) | `path_piece` | 沿曲线移动、标记路径进度 | 进度为 0 到 1，不代表物理时间 | [实例](projects/black-hole-video/scenes/visuals.py) |
| [指针时钟](docs/components/clock.png) | `clock` | 双钟比较、时间快慢 | 旋转指针时指定表心，速率另算 | [实例](projects/black-hole-time-dilation/scenes/visuals.py) |

#### 通用 · [components.drawing](components/drawing.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| 场景坐标 | `p` | 图元定位 | z 固定为零 | [实例](scripts/component_samples.py) |
| [线段](docs/components/bezier.png) | `line` | 辅助线、基准线 | 端点用二维数对 | [实例](projects/satellite-orbit/scenes/visuals.py) |
| [圆环](docs/components/ray.png) | `ring` | 标记范围、圆形边界 | 透明度只影响描边 | [实例](scripts/component_samples.py) |
| [实心圆](docs/components/ray.png) | `disc` | 圆形截面、背景圆、圆的面积 | 颜色参数在半径之前 | [实例](scripts/component_samples.py) |
| [圆角板](docs/components/shapes.png) | `plate` | 装饰板件 | 角度用弧度，圆角受短边限制 | [实例](projects/station-reboost/scenes/art.py) |
| [间距括线](docs/components/drawing.png) | `bracket` | 对比高度、测量距离 | 仅支持竖直方向 | [实例](scripts/component_samples.py) |
| [方向箭头](docs/components/drawing.png) | `arrow` | 运动方向、视线 | 端点为二维数对，力值比例需另算 | [实例](scripts/component_samples.py) |
| [标记点](docs/components/drawing.png) | `dot` | 控制点、交点 | 尺寸按场景单位给定 | [实例](scripts/component_samples.py) |
| [圆角面板](docs/components/drawing.png) | `panel` | 对比区域、说明框 | 以中心定位，半径与描边宽度须用关键字传入 | [实例](scripts/component_samples.py) |
| [直线虚线](docs/components/drawing.png) | `dash` | 延长线、参考线 | 端点为二维数对，曲线路径另选 dashed_path | [实例](scripts/component_samples.py) |
| [折线](docs/components/bezier.png) | `polyline` | 连接采样点、贝塞尔曲线 | 不自动闭合或平滑 | [实例](scripts/component_samples.py) |
| [多边形](docs/components/shapes.png) | `poly` | 填充截面、不规则区域 | 顶点用二维数对，透明度控制填充 | [实例](components/buoyancy.py) |
| [矩形](docs/components/shapes.png) | `rect` | 区域填充、方块正面 | 以中心定位，op 控制填充透明度 | [实例](components/buoyancy.py) |
| [实心条](docs/components/strip.png) | `bar` | 等分纸带、条形图 | 以中心定位，长度由调用处计算 | [实例](components/fractions.py) |

#### 通用 · [components.classroom](components/classroom.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [课堂文字](docs/components/question.png) | `text` | 课堂说明、对象标注 | 位置与边界需自行检查 | [实例](projects/buoyancy-scale/scenes/scene_01.py) |
| [课堂标题](docs/components/classroom.png) | `title` | 每幕标题、题面切换 | 超出安全区会报错，需精简或手动断行 | [实例](projects/buoyancy-scale/scenes/scene_01.py) |
| [课堂水印](docs/components/watermark.png) | `watermark` | 每幕署名 | 每幕只添加一次，独立封面不用 | [实例](projects/buoyancy-scale/scenes/scene_01.py) |
| [数学公式](docs/components/classroom.png) | `formula` | 公式排版、等式推导 | 输入用 TeX 语法，位置另设 | [实例](projects/fractions/scenes/paper.py) |
| [数值与单位](docs/components/reading.png) | `reading` | 仪表示数、长度读数 | 第一个子对象为数值，原点在数值右缘 | [实例](components/physics.py) |
| [读数动画](docs/components/reading.png) | `change_reading` | 仪表示数变化、数值递增 | value_at 接收 0 到 1，单位保持固定 | [实例](projects/buoyancy-scale/scenes/scene_01.py) |
| [提问与停顿](docs/components/question.png) | `ask_and_hold` | 预测后验证 | 停顿镜头三轨须为空，时长按实际任务安排 | [实例](projects/buoyancy-scale/scenes/scene_01.py) |

#### 通用 · [components.lesson](components/lesson.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| 镜头时间表 | `shots` | 定位制作时间 | 依赖 VIDEO_TIMELINE 和 VIDEO_SCENE | [实例](projects/fractions/scenes/scene_01.py) |
| 镜头计时器 | `Shot` | 动作与旁白同步 | 不同动作不可交错，同一动作的动画合并播放，最后调用 finish | [实例](projects/fractions/scenes/scene_01.py) |
| 保留题面 | `hold_question` | 独立思考 | 动作、旁白和字幕三轨须为空 | [实例](projects/satellite-orbit/scenes/scene_06.py) |

#### 通用 · [components.cover](components/cover.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [封面标题](docs/components/cover.png) | `heading` | 片名排版 | 输入断行需预先安排 | [实例](scripts/component_samples.py) |
| [封面画幅图标](docs/components/cover.png) | `frames` | 通用封面 | 需按目标画幅缩放定位 | [实例](scripts/component_samples.py) |
| 片名断行 | `wrap_title` | 双行片名 | 已有换行或短标题原样返回 | [实例](components/cover.py) |
| [课程封面场景](docs/components/cover.png) | `CourseCover` | 双画幅独立封面 | 从 VIDEO_PROJECT 读取项目，封面不加水印 | [实例](projects/station-reboost/cover.py) |

#### 通用 · [components.quality](components/quality.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| 文字边界检查 | `check_text` | 复核文字区域 | 固定正视相机，在镜头有效毫秒内记录 | [实例](docs/production.md) |
| 字幕同步检查 | `check_caption` | 动作对齐字幕 | 留白传 None，时间为镜头内毫秒 | [实例](docs/production.md) |
| 读数检查 | `check_reading` | 复核仪表读数 | 传入 DecimalNumber 和参数名，时间为镜头内毫秒 | [实例](docs/production.md) |

#### 通用 · [styles.classroom](styles/classroom.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| 课堂主题参数 | `Theme` | 定义课堂主题 | 冻结的数据类，颜色用十六进制值 | [实例](styles/classroom.py) |
| 选择课堂主题 | `theme_for` | 深浅色切换 | 仅 dark 选深色，其他值采用浅色 | [实例](projects/ship-buoyancy/scenes/visuals.py) |
| 课堂布局参数 | `Layout` | 字幕排版 | 横向边距按宽度比例，纵向从上缘计 | [实例](styles/classroom.py) |
| 画幅安全区 | `layout_for` | 适配横竖屏 | 返回相对比例，仍须检查实际画面 | [实例](components/classroom.py) |

#### 通用 · [styles.art](styles/art.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| 工程画风 | `art_style` | 场景与封面共用画风选择 | 深浅主题另由 style 控制 | [实例](projects/orbit-motion-study/cabin-release/scenes/scene_01.py) |
| 按画风填色 | `material_fill` | 封面主体、矢量物体明暗层次 | 仅用于支持填色的图形，方向按场景坐标传入 | [实例](components/cover.py) |

#### 通用 · [components.motion](components/motion.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| 连续镜头计时 | `Motion` | 连续运动、同步多组动作 | 按镜头内相对秒数调用 phase，可处理并行动作 | [实例](projects/orbit-motion-study/scenes/scene_01.py) |
| 五次缓动 | `smooth` | 连续运动、同步多组动作 | 匀速运动直接使用线性进度 | [实例](projects/orbit-motion-study/scenes/scene_01.py) |

#### 通用 · [components.guided](components/guided.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| 逐镜观察提示播放 | `guided_steps` | 固定机位的分步演示 | 每镜一句旁白，使用 cue 和 show 两个动作 | [实例](projects/planet-birth-disk-illustrated/scenes/art.py) |

#### 天文航天 · [components.astronomy](components/astronomy.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [轮廓地球（本地风格）](docs/components/earth.png) | `earth` | 地月关系、卫星绕地运动、地球引力 | 陆地为示意，半径不含外晕 | [实例](projects/satellite-orbit/scenes/visuals.py) |
| [云层地球（本地风格）](docs/components/shaded_earth.png) | `shaded_earth` | 空间站抬轨、地球近景 | 大陆和光照为示意，不适合精确地理定位 | [实例](projects/station-reboost/scenes/art.py) |
| [演示区星空](docs/components/blank_stars.png) | `blank_stars` | 卫星发射、太空背景 | 按横屏演示区布点，换画幅检查边缘 | [实例](projects/satellite-orbit/scenes/visuals.py) |
| [留白星空](docs/components/stars.png) | `stars` | 太空背景、地月系统、失重演示 | 按横屏布点，封面模式的留白偏左 | [实例](projects/orbital-weightlessness/scenes/art.py) |
| [边缘星空](docs/components/rim_stars.png) | `rim_stars` | 太空背景、轨道对照 | 竖屏可能裁掉两侧星点 | [实例](projects/station-reboost/scenes/art.py) |
| [远景卫星（本地风格）](docs/components/satellite.png) | `satellite` | 卫星为什么不会掉下来、环绕地球 | 翼板比例为示意 | [实例](projects/satellite-orbit/scenes/visuals.py) |
| [特写卫星（本地风格）](docs/components/detailed_satellite.png) | `detailed_satellite` | 卫星构造、卫星封面 | 通过返回对象调整大小和位置 | [实例](projects/satellite-orbit/cover.py) |
| [圆轨道弧](docs/components/circle_arc.png) | `circle_arc` | 月球绕地运动、为什么月亮不会掉下来、卫星运行 | 角度用弧度，仅画圆轨迹，不推算时间 | [实例](projects/satellite-orbit/scenes/visuals.py) |
| [水平发射轨迹](docs/components/launch.png) | `launch` | 同高度不同初速度、卫星为什么不会掉下来 | 无阻力，0 < R ≤ r0 且 0 < f ≤ 1。沿路径匀速播放不能表示真实速度 | [实例](projects/satellite-orbit/scenes/visuals.py) |
| [远景空间站（本地风格）](docs/components/small_station.png) | `small_station` | 轨道失重、空间站绕地 | 远景轮廓不展示舱内结构 | [实例](projects/orbital-weightlessness/scenes/art.py) |
| [特写空间站（本地风格）](docs/components/station.png) | `station` | 空间站抬轨、航天器特写 | 倾角用弧度，外观为示意 | [实例](projects/station-reboost/scenes/art.py) |

#### 天文航天 · [components.cabin](components/cabin.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [舱内组合（本地风格）](docs/components/inside.png) | `inside` | 舱内松手、相对运动 | 最后一项为坐标，只把前四项加入画面 | [实例](projects/orbital-weightlessness/scenes/art.py) |
| [空间站舱体（本地风格）](docs/components/inside.png) | `cabin` | 舱内参照系、失重 | 舱底以 FLOOR 定位 | [实例](projects/orbital-weightlessness/scenes/art.py) |
| [舷窗（本地风格）](docs/components/window.png) | `window` | 舱内视角 | 通过返回对象缩放 | [实例](components/cabin.py) |
| [宇航员（本地风格）](docs/components/astronaut.png) | `astronaut` | 宇航员为什么会失重、舱内松手 | 身体平移时同步更新肩关节坐标 | [实例](projects/orbital-weightlessness/scenes/art.py) |
| [舱内小球（本地风格）](docs/components/ball.png) | `ball` | 松手实验、相对运动 | 运动轨迹由场景安排 | [实例](projects/orbital-weightlessness/scenes/art.py) |
| [舱内面板](docs/components/inside.png) | `plate` | 舱体细节 | 默认圆角与通用板件不同 | [实例](projects/orbital-weightlessness/scenes/art.py) |

#### 天文航天 · [components.black_hole](components/black_hole.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [黑洞图标（本地风格）](docs/components/hole.png) | `hole` | 引力时间膨胀、双钟比较 | 投影环不代表实际物质分布或观测图 | [实例](projects/black-hole-time-dilation/scenes/visuals.py) |
| [吸积盘（本地风格）](docs/components/disk.png) | `disk` | 为什么黑洞照片一边亮、倾斜投影 | 投影高度系数不是角度，未模拟精确光线追踪 | [实例](projects/black-hole-video/scenes/visuals.py) |
| [黑洞中心圆（本地风格）](docs/components/disk.png) | `cyl` | 盘面前后遮挡 | 圆半径仅用于示意 | [实例](projects/black-hole-video/scenes/visuals.py) |
| [倾斜投影弧](docs/components/disk.png) | `orbit` | 吸积盘分层 | 角度用弧度，tilt 为高度系数 | [实例](projects/black-hole-video/scenes/visuals.py) |
| [盘面投影坐标](docs/components/disk.png) | `disk_project` | 计算倾斜圆环坐标 | 第三维固定为零 | [实例](components/black_hole.py) |
| [方向增亮系数](docs/components/disk.png) | `gain` | 定性解释亮度差异 | 速比绝对值须小于 1，仅供定性演示 | [实例](components/black_hole.py) |

#### 天文航天 · [components.orbital_art](components/orbital_art.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [浮雕地球（立体插画）](docs/components/relief_earth.png) | `relief_earth` | 舱外观察、轨道演示 | 海岸为手绘近似，固定视角，参数 n 为纹理边长 | [实例](projects/orbit-motion-study/scenes/scene_01.py) |
| [分层云带（立体插画）](docs/components/relief_earth.png) | `cloud_bands` | 舱外观察、轨道演示 | 初始位置配合浮雕地球，移动时注意球面边缘 | [实例](projects/orbit-motion-study/scenes/scene_01.py) |
| [渐变太阳翼空间站（立体插画）](docs/components/winged_lab.png) | `winged_lab` | 舱外观察、轨道演示 | 太阳翼为正面示意，不表示真实结构尺寸 | [实例](projects/orbit-motion-study/scenes/scene_01.py) |
| [舱外宇航员（立体插画）](docs/components/eva_suit.png) | `eva_suit` | 舱外观察、轨道演示 | 局部坐标以躯干为原点，转动关节须同步移动下游部件 | [实例](projects/orbit-motion-study/scenes/scene_01.py) |

#### 天文航天 · [components.cabin_art](components/cabin_art.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [渐变实验舱（立体插画）](docs/components/lab_shell.png) | `lab_shell` | 舱内放球、间距比较 | 舷窗未填入地球，非真实空间站构型 | [实例](projects/orbit-motion-study/cabin-release/scenes/scene_01.py) |
| [高光金球（立体插画）](docs/components/gold_ball.png) | `gold_ball` | 舱内放球、间距比较 | 设计坐标每 112.5 格为 1 场景单位 | [实例](projects/orbit-motion-study/cabin-release/scenes/scene_01.py) |
| [朝上托球手套（立体插画）](docs/components/open_glove.png) | `open_glove` | 舱内放球、间距比较 | 按朝右侧视设计，旋转时需同步更新腕关节 | [实例](projects/orbit-motion-study/cabin-release/scenes/scene_01.py) |
| 航天员松手动作（立体插画） | `release_rig` | 无推力释放小球 | 需配合 eva_suit 的部件顺序，接触点按 1600 × 900 设计坐标传入 | [实例](projects/orbit-motion-study/cabin-release/scenes/scene_01.py) |

#### 天文航天 · [components.cabin_flat](components/cabin_flat.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [扁平矢量实验舱（试验样片）](docs/components/flat_capsule.png) | `capsule` | 舱内放球、间距比较 | 左窗中心 (-449,-14)，舱底 y=194，需另加窗外景 | [实例](projects/orbit-motion-study/cabin-flat/scenes/scene_01.py) |
| [双色金球（试验样片）](docs/components/flat_amber_ball.png) | `amber_ball` | 舱内放球、间距比较 | 设计坐标每 112.5 格为 1 场景单位 | [实例](projects/orbit-motion-study/cabin-flat/scenes/scene_01.py) |
| [扁平矢量托球手套（试验样片）](docs/components/flat_palm.png) | `palm_up` | 舱内放球、间距比较 | 侧视，转动时与腕关节对齐 | [实例](projects/orbit-motion-study/cabin-flat/scenes/scene_01.py) |

#### 天文航天 · [components.lunar_art](components/lunar_art.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [相位立体月球（立体插画）](docs/components/lunar_globe.png) | `lunar_globe` | 月相视角对比、白昼月球辨认、日月食旁白的月面示意 | 程序示意，不能用于真实地貌定位或定量测光。地球阴影需由课程按几何关系单独绘制 | [实例](projects/moon-phase-geometry-illustrated/scenes/art.py) |

#### 天文航天 · [components.solar_art](components/solar_art.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [粒化光球与太阳黑子（立体插画）](docs/components/photosphere.png) | `photosphere` | 太阳发光与能量传递、太阳黑子对照、行星掩食光源 | 程序示意，不提供观测级测光或真实粒化运动。剖面边界仅作教具，非物理温度标尺 | [实例](projects/sun-fusion-longevity-illustrated/scenes/art.py) |

#### 天文航天 · [components.planet_art](components/planet_art.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [带侧光的行星球面（立体插画）](docs/components/planet_surface.png) | `planet_surface` | 火星在轨道与地面视角的比较、土星环前后遮挡下的带状云层、行星素材封面、卫星影子过境、天王星自转轴 | 地貌及云带是程序插画，非观测纹理。不包含环、轨道或科学尺寸比 | [实例](projects/mars-retrograde-illustrated/scenes/scene_01.py) |

#### 天文航天 · [components.galaxy_art](components/galaxy_art.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [透视旋涡星系（立体插画）](docs/components/spiral_galaxy.png) | `spiral_galaxy` | 深空观察与回看时间、引力透镜背景源与前景群、星系视角比较 | 不是实际天体的测光或形态复原。inclination 是轴比投影系数，非角度；不模拟透镜变形 | [实例](projects/gravitational-lens-images-illustrated/scenes/art.py) |

#### 天文航天 · [components.comet_art](components/comet_art.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [彗星离子尾与尘埃尾（立体插画）](docs/components/tail_bundle.png) | `tail_bundle` | 比较双尾的方向和形态、彗星越过近日点的相对几何、单集封面 | 示意曲率，不是给定轨道求出的形状。彗核和真实尘埃分布由课程提供 | [实例](projects/comet-tail-illustrated/scenes/art.py) |

#### 天文航天 · [components.reentry_capsule](components/reentry_capsule.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [带隔热盾的返回舱（立体插画）](docs/components/capsule.png) | `capsule` | 返回舱再入的视角示意、比较飞船与空间站外形、返回课封面 | 通用示意，不代表某一实物型号。不模拟热流、姿态控制或结构物理 | [实例](projects/spacecraft-deorbit-illustrated/scenes/episode.py) |

#### 天文航天 · [components.space_view](components/space_view.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [带光晕的星点](docs/components/star_point.png) | `star_point` | 天球北极 | 光晕不表示恒星半径 | [实例](projects/polaris-trails-illustrated/scenes/art.py) |
| [撞击坑剖面](docs/components/crater_profile.png) | `crater_profile` | 撞击与地表更新 | 只作定性比较，不模拟撞击动力学 | [实例](projects/lunar-crater-record-illustrated/scenes/art.py) |

#### 天文航天 · [components.sky_pair](components/sky_pair.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| 天文双图分步演示 | `SkyPair` | 轨道运动与速度曲线并排对照、比较两种观测条件 | 横屏正视布局，每幕三个镜头，使用 cue 与 show 两个串行动作。轨迹跟踪点按路径前进，不能作为物理计时器 | [实例](projects/stellar-reflex-illustrated/scenes/figures.py) |

#### 物理 · [components.buoyancy](components/buoyancy.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [水面与水体（本地风格）](docs/components/ship.png) | `water` | 船只漂浮 | y 为水面高度 | [实例](projects/ship-buoyancy/scenes/visuals.py) |
| [实心铁块（本地风格）](docs/components/cargo.png) | `block` | 铁块沉底、浸入水槽 | 宽高对应正面，不含侧面 | [实例](projects/ship-buoyancy/scenes/visuals.py) |
| [空心船壳（本地风格）](docs/components/shell.png) | `shell` | 铁块和空心船比较 | 排水区域须共用 x、y、w、h | [实例](projects/ship-buoyancy/scenes/visuals.py) |
| [排水区域](docs/components/shell.png) | `displacement` | 排开水的体积、浮力来源 | 宽高为正，y − h < wl ≤ y，仅画截面 | [实例](projects/ship-buoyancy/scenes/visuals.py) |

#### 物理 · [components.physics](components/physics.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [刻度水槽（本地风格）](docs/components/tank.png) | `tank` | 浸没实验、水槽上移 | 原点位于初始水面中点 | [实例](projects/buoyancy-scale/scenes/scene_01.py) |
| [数字测力计（本地风格）](docs/components/force_meter.png) | `force_meter` | 称重法测浮力 | 第二个子对象为读数，示数由外部给定 | [实例](projects/buoyancy-scale/scenes/scene_01.py) |
| [受力箭头](docs/components/force_arrow.png) | `force_arrow` | 三力平衡、引力方向 | 二维方向非零，力值和比例尺为正，同图共用比例尺 | [实例](projects/buoyancy-scale/scenes/scene_02.py) |

#### 光学 · [components.optics](components/optics.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [天空背景（本地风格）](docs/components/sky.png) | `sky` | 地面观测、高空观测 | 宽高用场景单位 | [实例](projects/rainbow-circle/scenes/visuals.py) |
| [地面（本地风格）](docs/components/sky.png) | `ground` | 地平线遮挡 | y 表示上缘，需按遮挡顺序叠放 | [实例](projects/rainbow-circle/scenes/visuals.py) |
| [太阳（本地风格）](docs/components/sky.png) | `sun` | 太阳位置、光源示意 | 射线长度超出圆盘半径 | [实例](projects/rainbow-circle/scenes/visuals.py) |
| [观察者眼睛（本地风格）](docs/components/eye.png) | `eye` | 观察位置、视线方向 | 只标示视点，光路需另画 | [实例](projects/rainbow-circle/scenes/visuals.py) |
| [光学圆弧](docs/components/rainbow.png) | `arc` | 视角标记、色带绘制 | 角度用弧度，起点约定与绕地圆弧不同 | [实例](projects/rainbow-circle/scenes/visuals.py) |
| [七色彩虹](docs/components/rainbow.png) | `rainbow` | 为什么彩虹是弯的、完整彩虹 | gap ≥ 0 且 r > 6 × gap | [实例](projects/rainbow-circle/scenes/visuals.py) |
| [水滴主虹光路](docs/components/ray.png) | `ray` | 雨滴中的光路、彩虹形成 | 单位球形水滴截面，1 < n < 2，仅适用主虹 | [实例](projects/rainbow-circle/scenes/visuals.py) |

#### 光学 · [components.space_view](components/space_view.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [行星落日](docs/components/twilight.png) | `twilight` | 尘埃散射 | 色彩示意，不可用于测光 | [实例](projects/mars-blue-sunset-illustrated/scenes/art.py) |

#### 光学 · [components.spectrum](components/spectrum.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [可见光谱带](docs/components/visible_band.png) | `visible_band` | 吸收光谱 | 示意色和线宽，不作光度分析 | [实例](projects/stellar-fingerprints-illustrated/scenes/art.py) |

#### 数学 · [components.curves](components/curves.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [贝塞尔曲线采样](docs/components/bezier.png) | `bezier` | 控制曲率、平滑路径 | 至少两个控制点和两个采样点，结果须另行连线 | [实例](projects/black-hole-video/scenes/paths.py) |
| [参数曲线](docs/components/parametric.png) | `parametric` | 正弦曲线、曲线对照 | fn 接收 0 到 1，分段数为正，参数不保证等弧长 | [实例](projects/station-reboost/scenes/art.py) |
| [虚线轨迹](docs/components/dashed_path.png) | `dashed_path` | 参考曲线、预测路径 | 段数为正，0 < fraction ≤ 1，不保证等弧长 | [实例](projects/station-reboost/scenes/art.py) |

#### 数学 · [components.fractions](components/fractions.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [等分纸带](docs/components/strip.png) | `strip` | 分数大小比较、平均分 | 宽高为正，整数份数满足 1 ≤ selected ≤ parts | [实例](projects/fractions/scenes/paper.py) |

#### 工程 · [components.buoyancy](components/buoyancy.py)

| 名称 | 接口 | 用途 | 使用条件 | 参考 |
|---|---|---|---|---|
| [集装箱（本地风格）](docs/components/cargo.png) | `cargo` | 轮船装货、吃水变化 | 重量与吃水深度另算 | [实例](projects/ship-buoyancy/scenes/visuals.py) |
| [集装箱轮船（本地风格）](docs/components/ship.png) | `ship` | 为什么铁船能浮起来、轮船装货 | y 是甲板高度，水面另画 | [实例](projects/ship-buoyancy/scenes/visuals.py) |

<!-- component-index:end -->

## 维护

有复用价值的新素材随首次制作入库。按[入库步骤](docs/components.md#首次制作就入库)在唯一的[所属分库](components/catalogs/)登记组件和实例，再补[样例构图](scripts/component_samples.py)。新增领域或调整栏目范围时同步[总索引](components/catalog.json)。同一张图可以展示多个接口。上方“组件索引”由工具生成，新增图例自动展示在补充图例区。手写导览可另补组合用法。星空缩略图放大了星点，水印图例仅展示字样。

```sh
uv run scripts/component_catalog.py --write --only earth
uv run scripts/component_catalog.py --sync
uv run scripts/component_catalog.py
```

第一条重绘指定图例并同步索引，可重复指定 `--only`，省略它会重绘全部。第二条仅同步参数和图鉴，无需在重绘后重复执行。第三条只读校验。打开新图核对形状和文字，底层图元变化时刷新所有相关图。

# LessonFrame · 可视化组件目录

[复用评分与候选目录](CANDIDATES.md) · [地球与轨道](#地球与轨道) · [空间站与人物](#空间站与人物) · [黑洞与时钟](#黑洞与时钟) · [天空与光路](#天空与光路) · [船与浮力](#船与浮力) · [数学与标注](#数学与标注) · [课堂与封面](#课堂与封面) · [维护](#维护)

先按图选对象，再从小节标题下的源码链接找函数。每组图下都有调用示例，组合图的完整写法见[渲染样例](scripts/component_samples.py)。这些 PNG 由 ManimGX 直接绘制，各图单独缩放，不能跨图比较大小。

在新课的场景文件顶部导入组件，在 `construct` 内创建对象。默认原点为画面中心，向右、向上为正，角度用弧度。每幕左上角只加一次公共水印，已有页眉提供水印时直接沿用。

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

用 `title` 检查标题边界，`watermark()` 固定左上角。主题由 `theme_for` 选择，`layout_for` 提供横、竖、方形安全区。`CourseCover` 支持自定义双画幅封面，用 `self.add_title(project["title"], w, h)` 自动按画幅排片名。`wrap_title`、`heading`、`frames` 负责断行、缩放和图标。

计时和停顿参见[可运行的分纸练习](projects/fractions/scenes/scene_01.py)。用 `Shot(self, shots()[镜头ID])` 创建计时器，按动作 ID 调用 `play`，最后 `finish()`。提问可用 `ask_and_hold`，已有题面时直接用 `hold_question`。静态图例只示意构图，停顿时长和运动路径需看预览视频。

## 维护

**图鉴 v1.1 · 2026-12-16**　按[评分规则](docs/component-reuse.md)从黑洞和空间站课程提取三种轨迹。

**图鉴 v1 · 2026-12-16**　首次整合 9 个工程的公共能力，保留两种地球、卫星和空间站。上方链接指向典型课程实例，后续变更可从各源码文件的 Git 历史追溯。

新增组件时在[样例表](scripts/component_samples.py)登记构图，在本页补图、参数、来源工程与变更说明。图例随源码入库。只改一幅时给 `--write` 追加 `--only earth`，可重复指定。改了底层图元时刷新所有相关图。生成后打开图片核对形状和文字。

```sh
uv run scripts/component_catalog.py --write
uv run scripts/component_catalog.py
```

第二条命令只读检查图例、尺寸与本地链接。修改公共源码会触发相关课程的分幕缓存失效，详见[组件使用与复查](docs/components.md)。

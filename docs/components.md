# 教学动画组件

先打开[可视化组件目录](../COMPONENTS.md)，按图挑选现有对象、核对参数和使用实例。目录覆盖天文航天、舱内人物、黑洞、光学、浮力、分数和通用绘图。图例与源码一起维护，课程专用的讲解顺序、画面布局和推导仍留在各工程。

跨课复用使用静态绝对导入。在分镜的 `assets` 中可写 `components.astronomy.earth` 等全名。原有课程的 `art.py`、`visuals.py` 和 `paper.py` 保留原入口，内部调用公共组件。首次迁移后，已改源码的工程下次合成前须重渲染受影响的幕，现有正片仍可播放。

### 2026-12-16 迁移复核

8 个工程改用提取后的组件，称重法浮力课沿用已有公共物理组件。分镜、时间轴、配音与正片保持原样。迁移前后在临时目录使用相同的无声时间轴和 ManimGX 0.1.1，以 640 × 360、3 fps 渲染 9 个工程的 48 幕及 3 个定制封面场景。首次对比发现远景空间站的圆角差异，修复后 51 份对照文件逐字节相同。此项检查覆盖低帧率画面，未重新制作或试听正式版本。

30 张图例通过目录检查，逐图查看缩略图后调整了星点大小和公式间距。全套 31 项测试通过，包括组件几何与共享依赖检查。5 项旧测试已按既有 1.3 秒幕间转场修正预期，合成器未改动。

[制作流程](production.md) · [预测与解释模板](../templates/predict-explain.md) · [分数课](../projects/fractions/scenes/) · [浮力课](../projects/buoyancy-scale/scenes/)

## 评估新增组件

先查[候选与复核记录](../CANDIDATES.md)，按[五项评分](component-reuse.md)判断复用价值。运行 `uv run scripts/component_reuse.py --find 关键词` 同时查图鉴、登记和选题。新增登记、跨课申请或关联选题状态变化后运行 `uv run scripts/component_reuse.py --write`。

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

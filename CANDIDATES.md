<!-- 由 scripts/component_reuse.py 生成，修改 components/reuse.json 后刷新。 -->
# 组件候选与复核记录

[可视化组件目录](COMPONENTS.md) · [评分规则](docs/component-reuse.md) · [登记源文件](components/reuse.json)

本页只列已评估的对象。分项依次为独立性、通用性、参数化、制作成本、未来需求。选题链接表示可能用途，跨课申请来自分镜。

## 待处理

当前没有待处理项。

## 候选（5）

### 轨道位置光标 · 6 分

`candidate:beacon` · [beacon](projects/station-reboost/scenes/art.py#L41) · [来源工程](projects/station-reboost/) · 1 + 2 + 1 + 0 + 2

可跟踪地面参照点或采样点。仅三层圆形，依赖本课图元和固定尺寸，先确认点径与轨迹线宽的关系。
- [space-006 · 为什么有的卫星看起来停在空中？](series/hundred-thousand-whys/space/README.md)
- [digital-008 · 为什么数字录音能还原连续的声音？](series/hundred-thousand-whys/digital/README.md)

### 引力形变网格 · 6 分

`candidate:gravity-grid` · [grid](projects/black-hole-video/scenes/scene_04.py#L20) · [来源工程](projects/black-hole-video/) · 1 + 1 + 1 + 2 + 1

可辅助说明引力透镜。形变幅度可调，中心与网格范围固定，需检查遮挡并标明教学比喻。
- [space-029 · 为什么同一个星系会在照片里出现好几次？](series/hundred-thousand-whys/space/README.md)

### 时间与高度坐标轴 · 6 分

`candidate:height-axes` · [axes](projects/station-reboost/scenes/art.py#L59) · [来源工程](projects/station-reboost/) · 1 + 2 + 1 + 0 + 2

心率、星光亮度都可按时间作图。位置可调，纵轴仍固定为平均高度，复用前需开放轴名与单位。
- [body-015 · 为什么运动时心跳和呼吸会一起加快？](series/hundred-thousand-whys/body/README.md)
- [space-028 · 为什么有些星星会有规律地变暗？](series/hundred-thousand-whys/space/README.md)

### 人物脚下的支撑面 · 5 分

`candidate:deck` · [deck](projects/orbital-weightlessness/scenes/scene_04.py#L5) · [来源工程](projects/orbital-weightlessness/) · 1 + 1 + 1 + 1 + 1

可演示站立乘客与车厢的接触。只接受横坐标，需把接触高度、宽度与脚底对齐方式拆开。
- [daily-017 · 为什么公交车刹车时人会向前倾？](series/hundred-thousand-whys/daily/README.md)

### 黑洞光源与观察者示意框 · 5 分

`candidate:ray-frame` · [frame_ray](projects/black-hole-video/scenes/scene_05.py#L23) · [来源工程](projects/black-hole-video/) · 1 + 1 + 1 + 1 + 1

可用于另一种引力透镜构图。仍绑定黑洞图标和两端标注，需允许替换中间天体及观察者。
- [space-029 · 为什么同一个星系会在照片里出现好几次？](series/hundred-thousand-whys/space/README.md)

## 已入库（3）

### 贝塞尔曲线采样 · 9 分

`components.curves.bezier` · [bezier](components/curves.py#L12) · [来源工程](projects/black-hole-video/) · 2 + 2 + 2 + 1 + 2

按任意控制点采样，可画多条示意光路或植物弯曲轮廓。保留控制点与采样数，不代替物理计算。
- [space-029 · 为什么同一个星系会在照片里出现好几次？](series/hundred-thousand-whys/space/README.md)
- [life-016 · 为什么窗边的幼苗会朝光弯曲？](series/hundred-thousand-whys/life/README.md)

### 虚线参照轨迹 · 8 分

`components.curves.dashed_path` · [dashed_path](components/curves.py#L31) · [来源工程](projects/station-reboost/) · 2 + 2 + 2 + 0 + 2

可标示原轨道或虚像反向延长线。与参数曲线共用坐标函数，可调整虚线密度和间隔。
- [space-008 · 为什么绕地球飞行的飞船要减速才能回来？](series/hundred-thousand-whys/space/README.md)
- [physics-007 · 为什么凸透镜能在屏幕上形成倒像？](series/hundred-thousand-whys/physics/README.md)

### 参数曲线 · 8 分

`components.curves.parametric` · [parametric](components/curves.py#L24) · [来源工程](projects/station-reboost/) · 2 + 2 + 2 + 0 + 2

输入位置函数即可画地月绕转或平抛路径。颜色、线宽和采样数可调，函数本身很短。
- [space-009 · 为什么月球绕着地球转，地球也在动？](series/hundred-thousand-whys/space/README.md)
- [physics-003 · 为什么水平抛出的球会画出一条抛物线？](series/hundred-thousand-whys/physics/README.md)

## 本课专用（1）

### 抬轨前后高度差文案 · 0 分

`candidate:altitude-delta` · [delta](projects/station-reboost/scenes/art.py#L65) · [来源工程](projects/station-reboost/) · 0 + 0 + 0 + 0 + 0

直接读取本课抬轨前后的两个字段并输出固定精度的公里数。保留在本课，作为低分判例。

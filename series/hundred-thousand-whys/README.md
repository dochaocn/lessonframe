# LF实验室 · 十万个为什么

**[打开太空篇第一季](space/README.md)**　·　[Codex 使用手册与提示词](../../docs/codex-manual.md)　·　[新集制作规范](style-guide.md)　·　[本机全部正片](../../VIDEOS.md)

每集用一个能看见的变化，回答一个能独立讲清的问题。当前只排太空篇。首季从黑洞照片和两只钟开始，跟着卫星进入近地轨道，最后用引力透镜和事件视界回看第一集。

## 按栏目选题

| 栏目 | 选题方向 | 首批题数 |
|---|---|---:|
| [太空篇 · 宇宙之谜](space/README.md) | 黑洞、轨道、月相、行星、星光 | 40 |
| [自然篇 · 神奇自然](nature/README.md) | 天气、地貌、海洋 | 40 |
| [生活篇 · 生活解密](daily/README.md) | 厨房、电器、日常现象 | 40 |
| [人体篇 · 身体的秘密](body/README.md) | 感官、运动、循环、消化 | 30 |
| [生物篇 · 生命奇迹](life/README.md) | 动物行为、植物生长、适应 | 30 |
| [工程篇 · 超级工程](engineering/README.md) | 结构、交通、能源、机械 | 30 |
| [理化篇 · 万物原理](physics/README.md) | 力、光、波、电磁、分子 | 30 |
| [数学篇 · 数学之美](math/README.md) | 几何、概率、增长、逻辑 | 30 |
| [科技篇 · 数字世界](digital/README.md) | 编码、通信、算法、人工智能 | 30 |

首批 300 题含已有的 3 部太空正片。候选和待制作题目均为策划草案，进入单集工程时再核查科学依据、可视化假设和讲解范围。初始难度分为入门、进阶、挑战，分别侧重直观观察、模型推理、抽象概念。

## 接着做

- 说“继续太空篇下一集”时，先读[太空篇目录](space/README.md)，优先接续制作中的工程，否则取最早的待制作集。每一篇、每一季从 EP01 独立编号，跨栏目引用要带篇名。保留已成片集号和原始片名。
- 每个问题只放入一个栏目。按主要解释对象归类。天体、轨道、航天和天文观测归太空篇，地球上的天气、地形等归自然篇。跨学科原理可复用，其他栏目成片不自动加入太空篇。
- 在[分类配置](categories.json)查栏目 ID，在该栏目下编辑 `topics.json`。选题 ID 如 `space-004` 永久保留，排序依靠 `season` 和 `episode`。同组前后题可作为延伸阅读，`related` 仅指向同栏选题。
- 候选只需编号、分组、题目、切入点、难度（1–3）、状态和关联题。排期时补入季号、集号、关键画面 `visual`，改成“待制作”。开工后记录 `project` 并改成“制作中”。通过[正式制作与复核](../../docs/production.md)后，填入相对仓库根目录的 `movie`，状态改为“已成片”。单集工程仍在 `projects/`。关联选题状态或标题变化后，按[组件评分规则](../../docs/component-reuse.md)运行 `uv run scripts/component_reuse.py --write` 刷新候选目录。
- 片名链接播放本机 MP4，进度链接打开单集说明。媒体不随 Git 同步。[本机全部正片](../../VIDEOS.md)同样按栏目、季号和集号排列。独立作品只在[分类配置](categories.json)的对应栏目下登记到 `standalone_projects`，不进选题库，不占 EP 集号。

从仓库根目录运行以下命令。第一行只读检查选题和各篇目录。调整选题或归类后，运行第二行更新各篇目录并核对视频文件，再运行第三行刷新本机全部正片。没有本机媒体时可省略 `--local` 并跳过第三行。

```sh
uv run series/hundred-thousand-whys/catalog.py
uv run series/hundred-thousand-whys/catalog.py --write --local
uv run scripts/video_build.py catalog
```

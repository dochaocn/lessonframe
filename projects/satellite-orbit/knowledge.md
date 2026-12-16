# 物理核查

## 依据与适用范围

- [NASA《Basics of Space Flight: Gravity & Mechanics》](https://science.nasa.gov/learn/basics-of-space-flight/chapter3-4/)：用切向速度与引力说明持续自由落体；圆轨道上的引力提供向心加速度。它不是把力和速度平衡，也不要求持续推进。所有轨道不一定都是圆形。
- [NOAA / NASA Space Place：Why Don't Satellites Fall Out of the Sky?](https://www.nesdis.noaa.gov/about/k-12-education/satellites-technology/why-dont-satellites-fall-out-of-the-sky)：轨道结合横向运动与地球引力。真实低轨有阻力，可能衰减再入；近地阻力效果参见 [NOAA 补充资料](https://www.nesdis.noaa.gov/news/why-dont-satellites-fall-out-of-the-sky)。
- 轨迹计算假设球对称地球、惯性参考系、忽略大气和其他摄动。画面并不表示把物体从地面横向扔出就能入轨。若近地点低于地表则截断轨迹，若近地点仍高于地表，低于同高度圆轨道速度的小幅偏差也能形成椭圆轨道。

## 数值

- 对比场景设置相同的起始半径 `r₀ = 1.20 R` 及切向方向。令 `f=v/v_c`；对于 `0<f<1`，起点是远地点，偏心率 `e=1−f²`，半通径 `p=r₀f²`，从远地点转过 `φ` 的半径为 `p/(1−e cos φ)`。
- f=0.70 时，理论近地点是 0.389R；f=0.90 时是 0.817R。两条模型轨迹都先触及 r=R，图上只画到交点。f=1 时 r=r₀，为闭合圆轨道。动画描线速度仅作讲解，不代表沿椭圆的物理瞬时速度。
- 近地例题取 `R=6371 km`、`h=400 km`、`μ=3.986004418×10¹⁴ m³/s²`，所以 `r=6771 km`。圆速 `√(μ/r)=7672.6 m/s` 约 7.67 km/s；一秒圆轨道弧长约 7.67 km。相对初始切线的径向偏离 `r(1−cos(vt/r))≈4.35 m`。公式采用稳定形式 `2r sin²(vt/(2r))`。不是说卫星的一秒海拔下降 4.35 米；它的离地高度保持不变。竖向比例特意放大。
- 题目设定瞬间把切向速度降为零，随后只受引力，物体就沿半径下落。关闭发动机并不消除原速度。衰减图没有将有阻力过程冒充精确的轨道积分或声称衰减中每一时刻的速度都更低。

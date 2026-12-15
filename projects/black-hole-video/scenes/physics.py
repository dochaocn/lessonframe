"""教学级物理近似：光路偏折与多普勒亮度。

这不是广义相对论模拟。光路用几何近似：光线经过黑洞附近时向黑洞方向偏折，
偏折角随最近距离增大而增大，并保证"背面光能绕到上方"的成像逻辑一致。
所有结果仅用于示意动画，画面需标注"示意模拟"。

若升级高精度模式：替换本模块为零测地线积分 + 逆向光线追踪，接口保持不变。
"""
from __future__ import annotations

import numpy as np

# 画面尺度（场景单位）：黑洞阴影半径、事件视界半径、吸积盘内外缘。
SHADOW_R = 0.9
HORIZON_R = 0.55
DISK_INNER = 1.6
DISK_OUTER = 4.2


def deflected_ray(start: np.ndarray, direction: np.ndarray, impact: float,
                  strength: float = 1.0, steps: int = 160, t_max: float = 9.0) -> np.ndarray:
    """从 start 沿 direction 出发、最近距离为 impact 的光线路径。

    用逐步转向近似：越靠近黑洞，向黑洞方向的转向越强；进入阴影半径内
    （impact 太小）则被捕获，返回的路径终止于视界附近。
    """
    pos = np.asarray(start, dtype=float)
    d = np.asarray(direction, dtype=float)
    d = d / np.linalg.norm(d)
    center = np.zeros(3)
    pts = [pos.copy()]
    captured = impact < HORIZON_R * 1.05
    for _ in range(steps):
        to_c = center - pos
        r = np.linalg.norm(to_c)
        if r < HORIZON_R * 0.9:
            break
        # 引力偏折：指向黑洞的单位向量，按 1/r^2 加权
        pull = to_c / r
        # 只在前进方向前方弯曲，避免远处抖动
        ahead = max(float(np.dot(pull, d)), 0.0)
        bend = strength * impact / max(r, 0.4) ** 2 * ahead * 0.12
        d = d + bend * pull
        d = d / np.linalg.norm(d)
        pos = pos + d * (t_max / steps)
        pts.append(pos.copy())
        if np.linalg.norm(pos) > 12:
            break
    return np.array(pts), captured


def doppler_factor(speed: float, cos_angle: float, gamma: float = 2.0) -> float:
    """相对论性多普勒增亮的定性因子：朝观察者运动（cos_angle>0）时 >1。

    speed 为归一化速度（0..1），cos_angle 为速度方向与视线夹角的余弦。
    仅用于画面亮度，不对应真实数值。
    """
    return 1.0 / gamma ** (speed * cos_angle)


def disk_brightness(angle_deg: float, phase: float, contrast: float = 0.6) -> float:
    """吸积盘某方位角的相对亮度：一侧亮、一侧暗的简化模型。

    angle_deg 为盘上点相对观察者的方位角，phase 为旋转相位。
    返回值约在 [1-contrast, 1+contrast]。
    """
    a = np.deg2rad(angle_deg + phase)
    return 1.0 + contrast * np.cos(a)
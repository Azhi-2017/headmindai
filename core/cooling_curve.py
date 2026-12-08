"""温度-时间冷却曲线与工艺路径生成模块。

区分三类曲线：
- 根据论文冷却速率重建的理想化路径（线性降温，非原始实验温度记录）；
- 简化牛顿冷却模型曲线（教学/模型估算）；
- 教学示意曲线（自由演示模式）。
本模块不输出未经实验标定的“真实”冷却曲线。
"""

from __future__ import annotations

import numpy as np


def _linear_cooling(T0: float, T_env: float, rate_c_per_s: float):
    """按恒定冷却速率生成理想化线性降温路径（时间单位：min）。"""
    rate_c_per_min = rate_c_per_s * 60.0
    if rate_c_per_min <= 0:
        rate_c_per_min = 1e-6
    total = max(0.0, (T0 - T_env) / rate_c_per_min)
    n = max(20, int(total / 0.05) + 1)
    t = np.linspace(0.0, total, n)
    T = np.clip(T0 - rate_c_per_min * t, T_env, T0)
    return t, T


def _newton_cooling(T0: float, T_env: float, k: float, t_end: float = 600.0, step: float = 0.5):
    """简化牛顿冷却：T(t) = T_env + (T0 - T_env) * exp(-k t)。"""
    if k <= 0:
        k = 1e-6
    times = [0.0]
    temps = [T0]
    while times[-1] < t_end and abs(temps[-1] - T_env) > 0.5:
        t = min(times[-1] + step, t_end)
        times.append(t)
        temps.append(T_env + (T0 - T_env) * float(np.exp(-k * t)))
    return np.asarray(times, dtype=float), np.asarray(temps, dtype=float)


def build_process_curve(
    heating_temp: float,
    holding_time: float,
    env_temp: float,
    cooling: dict,
) -> tuple[dict, str]:
    """生成完整加热-保温-冷却温度路径。

    cooling 参数：
    - {"kind": "linear", "rate_c_per_s": float}：按实验冷却速率重建的理想化路径；
    - {"kind": "newton", "k": float}：简化牛顿冷却（教学示意）。

    返回 (profile, 曲线标签)。profile 含 阶段/时间/min/温度/℃ 三个键。
    """
    T0 = float(heating_temp)
    hold = float(holding_time)
    env = float(env_temp)

    # 升温阶段
    ramp = 30.0
    t_ramp = np.linspace(0.0, ramp, 60)
    T_ramp = env + (T0 - env) * (t_ramp / ramp)

    # 保温阶段
    t_hold = np.linspace(ramp, ramp + hold, max(10, int(hold)))
    T_hold = np.full_like(t_hold, T0)

    # 冷却阶段
    if cooling.get("kind") == "linear":
        t_cool, T_cool = _linear_cooling(T0, env, float(cooling.get("rate_c_per_s", 1.0)))
        label = "根据论文冷却速率重建的理想化路径（非原始实验温度记录）"
    else:
        t_cool, T_cool = _newton_cooling(T0, env, float(cooling.get("k", 0.03)))
        label = "教学示意曲线（简化牛顿冷却模型，k 未实验标定）"
    t_cool = t_cool + ramp + hold

    phases = np.asarray(
        ["升温"] * len(t_ramp) + ["保温"] * len(t_hold) + ["冷却"] * len(t_cool)
    )
    profile = {
        "阶段": phases,
        "时间/min": np.concatenate([t_ramp, t_hold, t_cool]),
        "温度/℃": np.concatenate([T_ramp, T_hold, T_cool]),
    }
    return profile, label

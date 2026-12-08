"""核心模拟模块（第一阶段：占位与演示数据）。

本阶段不实现真实的热处理数值模型，所有曲线与动画均为明确标注的界面演示数据，
仅用于展示页面布局与交互流程，不可作为真实实验数据或可靠性能预测。
"""

from __future__ import annotations

import numpy as np

# 某些受限环境可能无法加载 pandas 原生模块，这里做降级处理，
# 保证界面仍可运行；在正常环境中会优先使用 pandas DataFrame。
try:
    import pandas as pd
    _HAS_PANDAS = True
except Exception:
    _HAS_PANDAS = False

from data import sample_data


class _ProfileFrame:
    """pandas 不可用时的极简表格容器，用于保证界面仍可运行。"""

    def __init__(self, columns, arrays):
        self.columns = list(columns)
        self._data = {name: arr for name, arr in zip(columns, arrays)}

    def __getitem__(self, key):
        return self._data[key]

    def __len__(self):
        return len(self._data[self.columns[0]])


def validate_heat_treatment(
    heating_temp: float, holding_time: float, cooling_method: str
) -> dict:
    """校验并规整热处理参数，返回规范后的参数与提示信息。"""
    warnings: list[str] = []

    try:
        heating_temp = float(heating_temp)
    except (TypeError, ValueError):
        heating_temp = 850.0
        warnings.append("加热温度无法识别，已回退为默认值 850℃。")

    try:
        holding_time = float(holding_time)
    except (TypeError, ValueError):
        holding_time = 60.0
        warnings.append("保温时间无法识别，已回退为默认值 60 分钟。")

    if heating_temp < 700 or heating_temp > 1000:
        heating_temp = max(700.0, min(1000.0, heating_temp))
        warnings.append("加热温度已按 700–1000℃ 范围自动修正。")

    if holding_time < 10 or holding_time > 180:
        holding_time = max(10.0, min(180.0, holding_time))
        warnings.append("保温时间已按 10–180 分钟范围自动修正。")

    if cooling_method not in sample_data.COOLING_METHODS:
        cooling_method = "空冷"
        warnings.append("未识别的冷却方式，已回退为空冷。")

    return {
        "heating_temp": heating_temp,
        "holding_time": holding_time,
        "cooling_method": cooling_method,
        "warnings": warnings,
    }


def cooling_k_for_method(cooling_method: str) -> float:
    """返回自由演示模式下各冷却方式的演示用冷却系数 k。

    该 k 未经过实验标定，不代表真实水冷/油冷换热系数。
    """
    return sample_data.COOLING_METHODS.get(cooling_method, {}).get("演示系数", 0.03)


def _demo_cooling_curve(start_temp, env_temp, cooling_k, max_minutes=600.0):
    """简化牛顿冷却：T(t) = T_env + (T0 - T_env) * exp(-k t)。"""
    times = [0.0]
    temps = [start_temp]
    step = 2.0
    while times[-1] < max_minutes and abs(temps[-1] - env_temp) > 1.0:
        t = times[-1] + step
        times.append(t)
        temps.append(env_temp + (start_temp - env_temp) * float(np.exp(-cooling_k * t)))
    return np.asarray(times, dtype=float), np.asarray(temps, dtype=float)


def build_process_profile(
    heating_temp: float,
    holding_time: float,
    cooling_k: float,
    env_temp: float = 25.0,
):
    """生成完整加热-保温-冷却温度曲线（演示模型）。

    正常环境下返回 pandas.DataFrame；pandas 不可用时返回 _ProfileFrame。
    数据列：阶段、时间/min、温度/℃。
    """
    temp = float(heating_temp)
    hold = float(holding_time)
    env = float(env_temp)

    # 升温阶段：环境温度升至目标温度，演示用升温时间 30 分钟
    ramp_minutes = 30.0
    t_ramp = np.linspace(0.0, ramp_minutes, 60)
    temp_ramp = env + (temp - env) * (t_ramp / ramp_minutes)

    # 保温阶段
    t_hold = np.linspace(ramp_minutes, ramp_minutes + hold, max(10, int(hold)))
    temp_hold = np.full_like(t_hold, temp)

    # 冷却阶段
    cool_t, cool_temp = _demo_cooling_curve(temp, env, cooling_k)
    cool_t = cool_t + ramp_minutes + hold

    phases = np.asarray(
        ["升温"] * len(t_ramp) + ["保温"] * len(t_hold) + ["冷却"] * len(cool_t)
    )
    time_all = np.concatenate([t_ramp, t_hold, cool_t])
    temp_all = np.concatenate([temp_ramp, temp_hold, cool_temp])

    columns = ["阶段", "时间/min", "温度/℃"]
    if _HAS_PANDAS:
        return pd.DataFrame(
            {columns[0]: phases, columns[1]: time_all, columns[2]: temp_all}
        )
    return _ProfileFrame(columns, [phases, time_all, temp_all])


def build_temperature_profile(
    heating_temp: float, holding_time: float, cooling_method: str
):
    """按冷却方式生成温度-时间演示曲线（自由演示模式封装）。"""
    return build_process_profile(
        heating_temp,
        holding_time,
        cooling_k_for_method(cooling_method),
        env_temp=25.0,
    )

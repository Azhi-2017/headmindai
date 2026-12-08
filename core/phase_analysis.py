"""CCT 相变数据读取与教学级判读模块。

依据已核验的 cct_45_static.csv 数据进行查询与判读。缺失字段保持空值，
不补 0；冷却速率超出实验范围时明确提示，不进行无依据外推。
"""

from __future__ import annotations

import numpy as np

from core import data_manager


# 相变字段名（与 cct_45_static.csv 表头一致），单位均为 ℃
_PHASE_FIELDS = {
    "铁素体": ("铁素体转变开始温度(℃)", "铁素体转变结束温度(℃)"),
    "珠光体": ("珠光体转变开始温度(℃)", "珠光体转变结束温度(℃)"),
    "贝氏体": ("贝氏体转变开始温度(℃)", "贝氏体转变结束温度(℃)"),
    "马氏体": ("马氏体转变开始温度(℃)", "马氏体转变结束温度(℃)"),
}

_NUMERIC_FIELDS = [
    "冷却速率(℃/s)",
    "铁素体转变开始温度(℃)",
    "铁素体转变结束温度(℃)",
    "珠光体转变开始温度(℃)",
    "珠光体转变结束温度(℃)",
    "贝氏体转变开始温度(℃)",
    "贝氏体转变结束温度(℃)",
    "马氏体转变开始温度(℃)",
    "马氏体转变结束温度(℃)",
]


def _to_float(value) -> float | None:
    """把单元格安全转换为浮点数；空值或无效值返回 None。"""
    if value is None:
        return None
    text = str(value).strip()
    if text == "" or text in ("待核验", "—", "-"):
        return None
    try:
        v = float(text)
    except (TypeError, ValueError):
        return None
    if np.isnan(v):
        return None
    return v


def _rows_for(material_name: str) -> list[dict]:
    """返回指定材料的 CCT 数据行。"""
    return [r for r in data_manager.load_cct() if r.get("材料牌号", "") == material_name]


def available_cooling_rates(material_name: str = "45钢") -> list[float]:
    """返回指定材料已有实验数据支持的冷却速率列表（升序）。"""
    rates = []
    for row in _rows_for(material_name):
        cr = _to_float(row.get("冷却速率(℃/s)"))
        if cr is not None:
            rates.append(cr)
    return sorted(set(rates))


def cooling_rate_range(material_name: str = "45钢") -> tuple[float, float]:
    """返回指定材料实验数据支持的冷却速率范围（min, max）。"""
    rates = available_cooling_rates(material_name)
    return (rates[0], rates[-1]) if rates else (0.0, 0.0)


def _interpolate_row(rate: float, lo_row: dict, hi_row: dict, lo_rate: float, hi_rate: float) -> dict:
    """在两条实验记录之间对数值字段做线性插值（标注为插值估算）。"""
    row = dict(lo_row)
    frac = (rate - lo_rate) / (hi_rate - lo_rate)
    for field in _NUMERIC_FIELDS:
        lo_v = _to_float(lo_row.get(field))
        hi_v = _to_float(hi_row.get(field))
        if lo_v is not None and hi_v is not None:
            row[field] = round(lo_v + (hi_v - lo_v) * frac, 1)
        else:
            row[field] = ""
    row["数据来源"] = f"{lo_row.get('数据来源','')}（插值估算）"
    return row


def query_cct(material_name: str, cooling_rate: float) -> tuple[dict | None, str]:
    """按材料与冷却速率查询 CCT 数据。

    返回 (row, 匹配方式)：
    - 精确匹配：存在对应冷却速率的数据行；
    - 插值估算：速率落在两条实验记录之间，做线性插值；
    - 超出范围：速率超出实验数据区间；
    - 无数据：没有可查询的数据。
    """
    rates = available_cooling_rates(material_name)
    if not rates:
        return None, "无数据"
    rate = float(cooling_rate)
    lo, hi = rates[0], rates[-1]
    if rate < lo or rate > hi:
        return None, "超出范围"

    rows = _rows_for(material_name)
    for row in rows:
        if _to_float(row.get("冷却速率(℃/s)")) == rate:
            return row, "精确匹配"

    # 寻找夹住 rate 的两条记录并插值
    by_rate = {}
    for row in rows:
        cr = _to_float(row.get("冷却速率(℃/s)"))
        if cr is not None:
            by_rate[cr] = row
    sorted_rates = sorted(by_rate)
    for i in range(len(sorted_rates) - 1):
        if sorted_rates[i] < rate < sorted_rates[i + 1]:
            return (
                _interpolate_row(
                    rate,
                    by_rate[sorted_rates[i]],
                    by_rate[sorted_rates[i + 1]],
                    sorted_rates[i],
                    sorted_rates[i + 1],
                ),
                "插值估算",
            )
    return None, "无数据"


def interpret_phases(cct_row: dict | None, cooling_rate: float | None = None) -> dict:
    """根据 CCT 数据行返回各相变区间的判读结果。"""
    results = {}
    if cct_row is None:
        for phase in _PHASE_FIELDS:
            results[phase] = {
                "状态": "当前工艺超出实验数据适用范围",
                "开始(℃)": "",
                "结束(℃)": "",
            }
        return results

    for phase, (start_field, end_field) in _PHASE_FIELDS.items():
        start = _to_float(cct_row.get(start_field))
        end = _to_float(cct_row.get(end_field))
        if start is not None and end is not None:
            status = "实验数据支持出现该相变"
        elif start is not None or end is not None:
            status = "根据当前数据，可能出现该相变"
        else:
            status = "当前数据不足以判断"
        results[phase] = {
            "状态": status,
            "开始(℃)": start if start is not None else "",
            "结束(℃)": end if end is not None else "",
        }
    return results


def phase_band_list(cct_row: dict | None) -> list[tuple[str, float, float]]:
    """返回可用于绘图标注的相变温度区间 [(相变名, 下限, 上限)]。"""
    if cct_row is None:
        return []
    bands = []
    for phase, (start_field, end_field) in _PHASE_FIELDS.items():
        start = _to_float(cct_row.get(start_field))
        end = _to_float(cct_row.get(end_field))
        if start is not None and end is not None:
            bands.append((phase, min(start, end), max(start, end)))
    return bands


def teaching_hint(cooling_rate: float) -> str:
    """自由演示模式下的定性教学说明（非实验数据）。"""
    if cooling_rate >= 20:
        return "冷却较快，教学上可能倾向于形成马氏体/贝氏体（定性示意，非实验结论）。"
    if cooling_rate >= 1:
        return "冷却中等，教学上可能出现贝氏体/珠光体混合组织（定性示意，非实验结论）。"
    return "冷却较慢，教学上倾向于形成铁素体+珠光体（定性示意，非实验结论）。"

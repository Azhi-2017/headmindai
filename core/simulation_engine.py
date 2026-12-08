"""热处理模拟引擎：整合冷却曲线与 CCT 相变判读（支持多材料）。"""

from __future__ import annotations

from core import cooling_curve, phase_analysis
from data import sample_data


def cooling_k_for_method(cooling_method: str) -> float:
    """自由演示模式冷却方式的演示用 k（未实验标定）。"""
    return sample_data.COOLING_METHODS.get(cooling_method, {}).get("演示系数", 0.03)


def visual_method_for_rate(rate_c_per_s: float) -> str:
    """把实验冷却速率粗略映射为 3D 视觉演示用的冷却方式（仅视觉）。"""
    if rate_c_per_s >= 20:
        return "水冷"
    if rate_c_per_s >= 5:
        return "油冷"
    if rate_c_per_s >= 1:
        return "空冷"
    return "炉冷"


def run_simulation(
    heating_temp: float,
    holding_time: float,
    env_temp: float,
    mode: str,
    material: dict | None = None,
    cooling_rate: float | None = None,
    cooling_method: str | None = None,
) -> dict:
    """运行一次热处理模拟，返回曲线、判读与说明。"""
    material = material or {}
    material_name = material.get("名称", "45钢")
    material_key = material.get("key", "45")
    is_aluminum = material_key == "6061"

    warnings: list[str] = []
    if heating_temp < 700 or heating_temp > 1000:
        warnings.append("加热温度超出 700–1000℃ 演示范围，结果仅作参考。")
    if not is_aluminum and heating_temp < 750:
        warnings.append("该温度较低，钢材是否完全奥氏体化需结合成分与加热条件判断，本系统不据此下结论。")

    # 实验数据模式且用户选了有效速率，并且材料有对应 CCT 数据时才走线性重建 + 相变判读
    use_linear = mode == "实验数据模式" and cooling_rate is not None
    row = None
    if use_linear:
        row, _match = phase_analysis.query_cct(material_name, cooling_rate)

    if use_linear and row is not None and not is_aluminum:
        profile, curve_label = cooling_curve.build_process_curve(
            heating_temp, holding_time, env_temp,
            {"kind": "linear", "rate_c_per_s": cooling_rate},
        )
        phases = phase_analysis.interpret_phases(row, cooling_rate)
        bands = phase_analysis.phase_band_list(row)
        sources = [f"CCT 数据来源：{row['数据来源']}"]
        science_notes = [
            "冷却速率越快，过冷奥氏体在更低温度下发生转变，组织趋于贝氏体、马氏体；冷却越慢则倾向铁素体+珠光体。",
            "相变开始温度不等于相变完成温度；表列区间为论文报告的转变温度范围，不代表最终组织比例。",
            "该判读仅适用于论文对应的试样成分与试验条件，不能直接外推到任意尺寸工件。",
        ]
    else:
        k = cooling_k_for_method(cooling_method) if cooling_method else cooling_k_for_method("空冷")
        profile, curve_label = cooling_curve.build_process_curve(
            heating_temp, holding_time, env_temp, {"kind": "newton", "k": k}
        )
        phases = {}
        bands = []
        if mode == "实验数据模式":
            curve_label = "教学示意曲线（该材料暂无已核验实验冷却数据，k 未标定）"
            note = (
                "6061 铝合金热处理为固溶+人工时效，不适用钢的 CCT 相变判读（本阶段未建模）。"
                if is_aluminum
                else f"该材料（{material_name}）暂无已核验 CCT 实验数据，无法进行相变判读。"
            )
            sources = [f"实验数据模式：{material_name} 无已核验 CCT 数据。"]
        else:
            note = (
                "6061 铝合金为固溶+时效强化，本阶段仅做冷却快慢的教学示意，不涉及时效析出模型。"
                if is_aluminum
                else phase_analysis.teaching_hint(k * 60.0)
            )
            sources = [f"自由演示模式（{material_name}）：无实验数据支持，仅作教学定性示意。"]
            warnings.append("自由演示模式：曲线与判读均为教学示意，非实验实测。")
        science_notes = [
            note,
            "示意模式使用简化牛顿冷却模型 dT/dt=-k(T-T_env)，k 为演示用综合系数，未经过实验标定。",
            "该曲线仅作教学示意，不能作为组织比例或性能的可靠依据。",
        ]

    if phases:
        phase_rows = [
            {
                "相变": name,
                "状态": phases[name]["状态"],
                "开始(℃)": phases[name]["开始(℃)"],
                "结束(℃)": phases[name]["结束(℃)"],
            }
            for name in ("铁素体", "珠光体", "贝氏体", "马氏体")
        ]
    else:
        phase_rows = []

    return {
        "材料名称": material_name,
        "材料牌号": material.get("牌号", "45"),
        "材料类别": material.get("类别", ""),
        "材料标准": material.get("标准", ""),
        "mode": mode,
        "heating_temp": heating_temp,
        "holding_time": holding_time,
        "env_temp": env_temp,
        "cooling_rate": cooling_rate,
        "cooling_method": cooling_method,
        "cooling_k": cooling_k_for_method(cooling_method) if mode != "实验数据模式" else None,
        "profile": profile,
        "curve_label": curve_label,
        "phase_rows": phase_rows,
        "bands": bands,
        "sources": sources,
        "science_notes": science_notes,
        "warnings": warnings,
    }

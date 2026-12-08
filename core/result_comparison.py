"""方案对比模块：参数对比、相变对比、性能趋势与对比结论。"""

from __future__ import annotations


def _short(status: str) -> str:
    if status == "实验数据支持出现该相变":
        return "支持"
    if status.startswith("根据当前数据"):
        return "可能"
    if status == "当前数据不足以判断":
        return "不足"
    if status.startswith("当前工艺超出"):
        return "超出范围"
    return status


def comparison_table(schemes: list) -> list[dict]:
    """方案参数对比表。"""
    rows = []
    for s in schemes:
        rows.append(
            {
                "方案": s["名称"],
                "材料": s.get("材料名称", s.get("材料牌号", "—")),
                "加热温度(℃)": s["加热温度"],
                "保温时间(min)": s["保温时间"],
                "冷却方式": s["冷却方式"] if s["冷却方式"] else "—",
                "冷却速率(℃/s)": s["冷却速率"] if s["冷却速率"] is not None else "—",
                "数据模式": s["冷却模式"],
                "数据来源": "S2实验数据" if s["冷却模式"] == "实验数据模式" else "教学示意",
            }
        )
    return rows


def phase_comparison_table(schemes: list) -> list[dict]:
    """各方案相变判读对比表。"""
    rows = []
    phases = ("铁素体", "珠光体", "贝氏体", "马氏体")
    for s in schemes:
        row = {"方案": s["名称"]}
        phase_rows = s["结果"].get("phase_rows") or []
        if phase_rows:
            for p in phase_rows:
                row[p["相变"]] = _short(p["状态"])
        else:
            for p in phases:
                row[p] = "示意(无实验)"
        rows.append(row)
    return rows


def performance_notes(scheme: dict) -> dict:
    """返回某方案的定性性能趋势说明（不输出精确数值）。"""
    phase_rows = scheme["结果"].get("phase_rows") or []
    supported = [p["相变"] for p in phase_rows if p["状态"] == "实验数据支持出现该相变"]

    effects = {
        "铁素体": "硬度/强度较低，塑性韧性较好。",
        "珠光体": "强度硬度中等，韧性中等。",
        "贝氏体": "强度较高，韧性介于珠光体与马氏体之间。",
        "马氏体": "硬度强度高，塑性韧性较低。",
    }
    if supported:
        possible = "、".join(supported)
        effect_text = "；".join(effects[p] for p in supported if p in effects)
    else:
        possible = "（无实验数据支持，仅定性教学说明）"
        effect_text = "当前数据不足以定量判断组织对性能的影响。"

    if scheme["冷却模式"] == "自由演示模式":
        quant = "自由演示模式无实验数据支持，不能输出硬度/强度等精确数值。"
    else:
        quant = "实验数据支持组织判读，但本系统没有经验证的预测模型，不输出硬度/强度精确数值。"

    return {
        "可能组织": possible,
        "性能影响": effect_text,
        "定量判断": quant,
    }


def comparison_conclusion(schemes: list) -> str:
    """根据方案参数与判读结果生成本地对比结论（模板规则，非 AI）。"""
    if not schemes:
        return "请先保存至少两个方案以生成对比结论。"

    lines = ["### 对比结论（本地规则生成，非 AI）", ""]

    lines.append("**工艺参数差异**")
    for s in schemes:
        rate = s["冷却速率"] if s["冷却速率"] is not None else "—"
        lines.append(f"- {s['名称']}：加热 {s['加热温度']}℃，保温 {s['保温时间']} min，冷却速率 {rate} ℃/s（{s['冷却模式']}）。")

    lines.append("")
    lines.append("**温度变化差异**")
    rates = [s["冷却速率"] for s in schemes if s["冷却速率"] is not None]
    if rates:
        fast = max(schemes, key=lambda x: (x["冷却速率"] if x["冷却速率"] is not None else -1))
        slow = min(schemes, key=lambda x: (x["冷却速率"] if x["冷却速率"] is not None else float("inf")))
        lines.append(f"- 冷却速率越高降温越快：{fast['名称']} 最快，{slow['名称']} 最慢（仅比较已保存方案）。")
    lines.append("")

    lines.append("**相变判读差异**")
    for s in schemes:
        phase_rows = s["结果"].get("phase_rows") or []
        if phase_rows:
            summary = "，".join(f"{p['相变']}{_short(p['状态'])}" for p in phase_rows)
        else:
            summary = "自由演示模式，仅定性教学示意"
        lines.append(f"- {s['名称']}：{summary}。")
    lines.append("")

    lines.append("**组织变化解释**")
    for s in schemes:
        notes = performance_notes(s)
        lines.append(f"- {s['名称']}：{notes['可能组织']}；{notes['性能影响']}")
    lines.append("")

    lines.append("**数据可靠性说明**")
    for s in schemes:
        if s["冷却模式"] == "实验数据模式":
            lines.append(f"- {s['名称']} 使用 S2 论文已核验 CCT 数据，判读有实验依据。")
        else:
            lines.append(f"- {s['名称']} 为自由演示模式，仅教学示意，无实验数据支持。")
    lines.append("- 本结论不推荐“最优热处理工艺”，仅对比各方案差异；不同论文数据未混用。")

    return "\n".join(lines)

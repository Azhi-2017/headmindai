"""报告数据对象：把模拟结果或方案整理成统一的报告数据。"""

from __future__ import annotations


LIMITATIONS = [
    "本系统属于教学级模拟，不是工业级热处理仿真软件。",
    "3D 动画不是实际三维温度场，仅是温度阶段的视觉表达。",
    "组织示意图不是实际金相照片，不构成微观组织定量模拟。",
    "性能趋势为定性解释，不等于精确性能预测。",
    "实验数据的适用范围有限，仅针对对应论文试样与试验条件。",
    "不把 AISI 1045 数据直接当作任意 45 钢试样数据。",
]


def collect(scheme: dict) -> dict:
    """从方案（或伪方案）中收集报告所需数据。"""
    result = scheme["结果"]
    return {
        "方案名称": scheme.get("名称", "当前模拟"),
        "创建时间": scheme.get("创建时间", ""),
        "材料": scheme.get("材料名称") or result.get("材料名称", "45钢"),
        "牌号": scheme.get("材料牌号") or result.get("材料牌号", "45"),
        "标准": scheme.get("材料标准") or result.get("材料标准", "GB/T 699—2015《优质碳素结构钢》"),
        "试样信息": "论文试样实测成分见数据来源页（仅 45 钢有 S2/S3 论文试样数据）",
        "加热温度": scheme["加热温度"],
        "保温时间": scheme["保温时间"],
        "环境温度": scheme.get("环境温度", 25),
        "冷却模式": scheme["冷却模式"],
        "冷却方式": scheme.get("冷却方式"),
        "冷却速率": scheme.get("冷却速率"),
        "曲线标签": result["curve_label"],
        "profile": result["profile"],
        "phase_rows": result.get("phase_rows") or [],
        "science_notes": result.get("science_notes") or [],
        "sources": result.get("sources") or [],
        "warnings": result.get("warnings") or [],
        "局限性": LIMITATIONS,
    }

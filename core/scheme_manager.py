"""热处理方案管理模块：创建、修改与删除方案。"""

from __future__ import annotations

from datetime import datetime


MAX_SCHEMES = 4


def build_scheme(name: str, params: dict, result: dict, material: dict | None = None) -> dict:
    """根据参数与模拟结果构造一个方案。"""
    material = material or {}
    return {
        "名称": (name or "").strip() or "未命名方案",
        "材料牌号": material.get("牌号", result.get("材料牌号", "45")),
        "材料名称": material.get("名称", result.get("材料名称", "45钢")),
        "材料类别": material.get("类别", result.get("材料类别", "")),
        "材料标准": material.get("标准", result.get("材料标准", "")),
        "加热温度": params["heating_temp"],
        "保温时间": params["holding_time"],
        "环境温度": params["env_temp"],
        "冷却模式": params["mode"],
        "冷却方式": params.get("cooling_method"),
        "冷却速率": params.get("cooling_rate"),
        "数据来源": result.get("sources", [""])[0],
        "创建时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "结果": result,
    }


def upsert(schemes: list, scheme: dict) -> tuple[list, str]:
    """新增或覆盖同名方案。"""
    for i, existing in enumerate(schemes):
        if existing["名称"] == scheme["名称"]:
            updated = list(schemes)
            updated[i] = scheme
            return updated, f"已更新方案「{scheme['名称']}」"
    if len(schemes) >= MAX_SCHEMES:
        return schemes, f"最多保存 {MAX_SCHEMES} 个方案，请先删除一个再新增。"
    return schemes + [scheme], f"已保存方案「{scheme['名称']}」"


def remove(schemes: list, name: str) -> tuple[list, str]:
    """按名称删除方案。"""
    updated = [s for s in schemes if s["名称"] != name]
    if len(updated) == len(schemes):
        return schemes, f"未找到方案「{name}」"
    return updated, f"已删除方案「{name}」"

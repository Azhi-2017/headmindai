"""分析报告生成模块（本地模板报告，不依赖外部 AI 与 API）。"""

from __future__ import annotations


def generate_report(context: dict) -> str:
    """根据模拟上下文生成 Markdown 报告。"""
    lines: list[str] = []
    lines.append("# HeatMind AI 分析报告")
    lines.append("")
    lines.append("> 本报告由本地模板生成，不依赖外部 AI。报告内容仅基于系统已录入的数据与演示模型。")
    lines.append("")

    lines.append("## 1. 材料信息")
    for item in context.get("材料信息", []):
        lines.append(f"- {item}")
    lines.append("")

    lines.append("## 2. 热处理工艺参数")
    for item in context.get("工艺参数", []):
        lines.append(f"- {item}")
    lines.append("")

    lines.append("## 3. 冷却条件")
    for item in context.get("冷却条件", []):
        lines.append(f"- {item}")
    lines.append("")

    lines.append("## 4. 温度变化分析")
    for item in context.get("温度分析", []):
        lines.append(f"- {item}")
    lines.append("")

    lines.append("## 5. CCT 相变判读")
    for item in context.get("相变判读", []):
        lines.append(f"- {item}")
    lines.append("")

    lines.append("## 6. 可能的组织变化")
    for item in context.get("组织变化", []):
        lines.append(f"- {item}")
    lines.append("")

    lines.append("## 7. 性能趋势定性解释")
    for item in context.get("性能趋势", []):
        lines.append(f"- {item}")
    lines.append("")

    lines.append("## 8. 数据来源")
    for item in context.get("数据来源", []):
        lines.append(f"- {item}")
    lines.append("")

    lines.append("## 9. 模型假设与局限性")
    for item in context.get("模型假设与局限", []):
        lines.append(f"- {item}")
    lines.append("")

    return "\n".join(lines)

"""报告模板与 AI 提示词模板。"""

from __future__ import annotations


def render_markdown(data: dict) -> str:
    """生成本地 Markdown 报告（不调用外部 AI）。"""
    lines: list[str] = []
    lines.append("# HeatMind AI 热处理工艺模拟分析报告")
    lines.append("")
    lines.append(f"> 方案：{data['方案名称']}　生成时间：{data['创建时间'] or '—'}")
    lines.append("")

    lines.append("## 1. 材料基本信息")
    lines.append(f"- 材料牌号：{data['牌号']}")
    lines.append(f"- 材料标准：{data['标准']}")
    lines.append(f"- 数据来源：{'；'.join(data['sources']) if data['sources'] else '—'}")
    lines.append(f"- 试样信息：{data['试样信息']}")
    lines.append("- 数据适用范围：仅适用于对应论文试样的成分与试验条件，不能直接外推到任意尺寸工件。")
    lines.append("")

    lines.append("## 2. 热处理工艺参数")
    lines.append(f"- 加热温度：{data['加热温度']} ℃")
    lines.append(f"- 保温时间：{data['保温时间']} min")
    lines.append(f"- 环境温度：{data['环境温度']} ℃")
    lines.append(f"- 冷却模式：{data['冷却模式']}")
    lines.append(f"- 冷却方式：{data['冷却方式'] if data['冷却方式'] else '—'}")
    lines.append(f"- 冷却速率：{data['冷却速率'] if data['冷却速率'] is not None else '—'} ℃/s")
    lines.append("")

    lines.append("## 3. 温度变化分析")
    lines.append(f"- 曲线类型：{data['曲线标签']}")
    lines.append("- 加热阶段：环境温度线性升温至设定温度（演示）。")
    lines.append("- 保温阶段：在设定温度恒温保持。")
    lines.append("- 冷却阶段：按所选冷却速率/方式降温（性质见曲线类型）。")
    lines.append("")

    lines.append("## 4. CCT 相变判读")
    if data["phase_rows"]:
        lines.append("| 相变 | 状态 | 开始(℃) | 结束(℃) |")
        lines.append("| --- | --- | --- | --- |")
        for r in data["phase_rows"]:
            lines.append(
                f"| {r['相变']} | {r['状态']} | {r['开始(℃)'] or '—'} | {r['结束(℃)'] or '—'} |"
            )
    else:
        lines.append("- 自由演示模式：无实验数据支持，仅定性教学示意。")
    lines.append("")

    lines.append("## 5. 组织变化分析")
    for note in data["science_notes"]:
        lines.append(f"- {note}")
    lines.append("")

    lines.append("## 6. 性能趋势分析")
    lines.append("- 本系统不输出硬度、强度、韧性等精确数值，仅做定性解释。")
    lines.append("")

    lines.append("## 7. 数据来源")
    for src in data["sources"]:
        lines.append(f"- {src}")
    lines.append("")

    lines.append("## 8. 模型假设与局限性")
    for lim in data["局限性"]:
        lines.append(f"- {lim}")
    return "\n".join(lines)


def build_prompt(data: dict) -> tuple[str, str]:
    """构造 AI 系统提示词与用户输入（只发送结构化结果，不发送代码/文件）。"""
    system = (
        "你是材料科学与工程领域的教学辅助分析工具。你只能依据用户提供的结构化数据"
        "和明确的材料学知识进行解释。不得编造实验数据、文献、论文作者、DOI 或标准条款；"
        "不得把模型估算结果说成实验实测结果；不得把定性趋势说成精确数值预测；"
        "不得把 AISI 1045 数据直接当作任意 45 钢试样数据；不得在数据不足时强行得出"
        "组织比例或硬度结论。如果证据不足，应明确写出“现有数据不足以支持该结论”。"
        "报告必须区分：实验数据、模型计算结果、教学示意数据、定性分析。"
    )
    phase_lines = [
        f"{r['相变']}：{r['状态']}（开始 {r['开始(℃)'] or '—'}℃，结束 {r['结束(℃)'] or '—'}℃）"
        for r in data["phase_rows"]
    ] or ["自由演示模式，无实验数据支持"]
    user = (
        "请基于以下结构化结果生成一份专业的热处理工艺模拟分析报告，"
        "解释温度曲线、冷却条件与组织变化的关系、总结材料学原理、"
        "整理成专业报告语言，并指出当前数据不足的地方。\n\n"
        f"材料：{data['材料']}（{data['牌号']}，{data['标准']}）\n"
        f"工艺参数：加热 {data['加热温度']}℃，保温 {data['保温时间']}min，环境 {data['环境温度']}℃\n"
        f"冷却条件：模式 {data['冷却模式']}，方式 {data['冷却方式'] or '—'}，"
        f"速率 {data['冷却速率'] if data['冷却速率'] is not None else '—'} ℃/s\n"
        f"曲线性质：{data['曲线标签']}\n"
        f"相变判读：{'；'.join(phase_lines)}\n"
        f"数据来源：{'；'.join(data['sources']) if data['sources'] else '—'}\n"
        f"模型局限性：{'；'.join(data['局限性'])}"
    )
    return system, user

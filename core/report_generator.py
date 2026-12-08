"""报告生成器：本地报告、AI 报告、一致性检查与导出。"""

from __future__ import annotations

from io import BytesIO

from core import ai_client, report_template


def generate_local(data: dict) -> str:
    """生成本地 Markdown 报告。"""
    return report_template.render_markdown(data)


def check_consistency(data: dict, text: str) -> list[str]:
    """对 AI 报告做基本数据一致性检查。"""
    issues = []
    checks = {
        "材料牌号": data["牌号"],
        "加热温度": str(data["加热温度"]),
        "保温时间": str(data["保温时间"]),
    }
    for label, value in checks.items():
        if value and value not in text:
            issues.append(f"报告中未找到{label}「{value}」")
    if data["冷却方式"] and data["冷却方式"] not in text:
        issues.append(f"报告中未找到冷却方式「{data['冷却方式']}」")
    return issues


def generate_ai(data: dict) -> tuple[str | None, str]:
    """生成 AI 辅助报告；未配置 API 时返回提示，不影响本地报告。"""
    config = ai_client.load_config()
    if not ai_client.is_configured(config):
        return None, "尚未配置 AI API（需要 HEATMIND_AI_API_KEY、HEATMIND_AI_BASE_URL、HEATMIND_AI_MODEL），本地报告仍可正常使用。"
    system, user = report_template.build_prompt(data)
    try:
        text = ai_client.chat(config, system, user)
    except Exception as exc:  # noqa: BLE001
        return None, f"AI 调用失败：{exc}"
    issues = check_consistency(data, text)
    status = "一致性检查：通过" if not issues else "一致性检查发现问题：" + "；".join(issues)
    return text, status


def _curve_png(data: dict) -> bytes | None:
    """用 Plotly + kaleido 渲染温度曲线为 PNG；失败返回 None。"""
    try:
        import plotly.io as pio

        from core.visualization import plot_temperature_curve

        fig = plot_temperature_curve(data["profile"], phase_bands=None)
        fig.update_layout(width=760, height=420)
        return pio.to_image(fig, format="png", scale=1)
    except Exception:  # noqa: BLE001
        return None


def export_pdf(data: dict) -> bytes:
    """用 reportlab 生成 PDF 报告（含参数表、相变表与温度曲线图）。"""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont
    from reportlab.platypus import (
        HRFlowable,
        Image,
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )

    try:
        pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
        font = "STSong-Light"
    except Exception:  # noqa: BLE001
        font = "Helvetica"

    title = ParagraphStyle("title", fontName=font, fontSize=17, leading=22, spaceAfter=14, alignment=1)
    heading = ParagraphStyle("heading", fontName=font, fontSize=12.5, leading=17, spaceBefore=10, spaceAfter=5)
    body = ParagraphStyle("body", fontName=font, fontSize=10, leading=15)
    small = ParagraphStyle("small", fontName=font, fontSize=8.5, leading=12, textColor=colors.HexColor("#555555"))

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, title="HeatMind AI 报告", topMargin=36, bottomMargin=36)
    story = []

    story.append(Paragraph("HeatMind AI 热处理工艺模拟分析报告", title))
    story.append(Paragraph(f"方案：{data['方案名称']}　生成时间：{data['创建时间'] or '—'}", small))
    story.append(Spacer(1, 8))

    def section(text: str):
        story.append(Paragraph(text, heading))

    def bullets(items):
        for item in items:
            story.append(Paragraph(f"• {item}", body))
            story.append(Spacer(1, 2))

    section("1. 材料基本信息")
    bullets([
        f"材料牌号：{data['牌号']}；材料标准：{data['标准']}",
        f"数据来源：{'；'.join(data['sources']) if data['sources'] else '—'}",
        f"试样信息：{data['试样信息']}",
        "数据适用范围：仅适用于对应论文试样的成分与试验条件。",
    ])

    section("2. 热处理工艺参数")
    param_rows = [
        ["参数", "数值"],
        ["加热温度", f"{data['加热温度']} ℃"],
        ["保温时间", f"{data['保温时间']} min"],
        ["环境温度", f"{data['环境温度']} ℃"],
        ["冷却模式", data["冷却模式"]],
        ["冷却方式", data["冷却方式"] or "—"],
        ["冷却速率", f"{data['冷却速率']} ℃/s" if data["冷却速率"] is not None else "—"],
    ]
    table = Table(param_rows, colWidths=[120, 260])
    table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), font),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef5")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#b8c2cf")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(table)

    section("3. 温度变化分析")
    bullets([f"曲线类型：{data['曲线标签']}", "加热阶段：环境温度线性升温至设定温度（演示）。", "保温阶段：恒温保持。", "冷却阶段：按所选速率/方式降温。"])
    png = _curve_png(data)
    if png:
        img = Image(BytesIO(png), width=430, height=238)
        img.hAlign = "CENTER"
        story.append(img)
    else:
        story.append(Paragraph("（温度曲线图片未能生成，请以页面图表为准。）", small))

    section("4. CCT 相变判读")
    if data["phase_rows"]:
        phase_rows = [["相变", "状态", "开始(℃)", "结束(℃)"]]
        for r in data["phase_rows"]:
            phase_rows.append([r["相变"], r["状态"], str(r["开始(℃)"] or "—"), str(r["结束(℃)"] or "—")])
        ptable = Table(phase_rows, colWidths=[80, 180, 70, 70])
        ptable.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), font),
            ("FONTSIZE", (0, 0), (-1, -1), 9.5),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef5")),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#b8c2cf")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(ptable)
    else:
        bullets(["自由演示模式：无实验数据支持，仅定性教学示意。"])

    section("5. 组织变化分析")
    bullets(data["science_notes"] or ["—"])
    section("6. 性能趋势分析")
    bullets(["本系统不输出硬度、强度、韧性等精确数值，仅做定性解释。"])
    section("7. 数据来源")
    bullets(data["sources"] or ["—"])
    section("8. 模型假设与局限性")
    bullets(data["局限性"])

    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc")))
    story.append(Paragraph("本报告由 HeatMind AI 本地模板生成，不依赖外部 AI。", small))
    doc.build(story)
    return buf.getvalue()

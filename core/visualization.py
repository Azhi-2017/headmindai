"""可视化与界面主题模块。

包含全局工业风主题 CSS、Plotly 图表绘制与通用占位卡片工具。
图表绘制直接基于 NumPy 数组，避免对 pandas 的运行时硬依赖。
"""

from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
import streamlit as st


# 工业科技风全局主题（深蓝黑 + 金属灰 + 炉火橙红）
_CSS = """
<style>
:root{
  --bg:#0a0f16; --panel:#111a26; --panel-deep:#0d141e; --line:#263242;
  --metal:#93a3b5; --bright:#e7eef6; --fire:#ff7a1a; --fire-red:#ff4d2e;
}
.stApp{background:radial-gradient(1400px 700px at 75% -10%, #162238 0%, #0a0f16 58%) !important;}
[data-testid="stHeader"]{background:transparent;}
.block-container{padding-top:2.2rem; padding-bottom:3rem; max-width:1180px;}
h1,h2,h3,h4{color:var(--bright) !important; letter-spacing:.4px;}
p,li,span,label{color:var(--metal);}
hr{border-color:var(--line);}
[data-testid="stSidebar"]{background:#0c121b; border-right:1px solid var(--line);}
.hm-hero{border:1px solid var(--line); border-radius:18px; padding:34px 30px;
  background:linear-gradient(160deg,#111c2a 0%,#0d141e 100%);
  box-shadow:0 8px 32px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.04);}
.hm-hero .hm-title{font-size:2.7rem; font-weight:800; color:#fff; margin:0;
  text-shadow:0 0 22px rgba(255,122,26,.45);}
.hm-hero .hm-sub{font-size:1.05rem; color:var(--bright); margin-top:6px;}
.hm-hero .hm-slogan{font-size:1.25rem; color:var(--fire); margin-top:16px; font-weight:600;}
.hm-card{background:linear-gradient(180deg,#131c28 0%,#0f1620 100%);
  border:1px solid var(--line); border-radius:14px; padding:18px 20px;
  box-shadow:0 6px 22px rgba(0,0,0,.35);}
.hm-card h4{margin-top:0; color:var(--bright) !important;}
.hm-tag{display:inline-block; padding:3px 10px; border-radius:999px; font-size:.78rem;
  color:#ffb98a; background:rgba(255,122,26,.12); border:1px solid rgba(255,122,26,.35);}
.hm-note{color:var(--metal); font-size:.86rem; line-height:1.6;}
.stButton>button[kind="primary"]{background:linear-gradient(135deg,#ff7a1a,#ff4d2e) !important;
  border:none !important; color:#fff !important; font-weight:700; border-radius:10px;
  box-shadow:0 0 18px rgba(255,122,26,.35);}
.stButton>button[kind="primary"]:hover{box-shadow:0 0 26px rgba(255,122,26,.55);}
[data-testid="stMetric"]{background:var(--panel); border:1px solid var(--line);
  border-radius:12px; padding:12px 14px;}
[data-testid="stMetricValue"]{color:var(--fire);}
</style>
"""


def apply_global_css() -> None:
    """注入全局工业科技风主题。"""
    st.markdown(_CSS, unsafe_allow_html=True)


def demo_badge() -> str:
    """返回“界面演示数据”标记的 HTML。"""
    return '<span class="hm-tag">界面演示数据 · 非真实计算</span>'


def render_card(title: str, body: str) -> None:
    """渲染一张统一样式的信息卡片。"""
    st.markdown(
        f'<div class="hm-card"><h4>{title}</h4><div>{body}</div></div>',
        unsafe_allow_html=True,
    )


def _style_fig(fig: go.Figure, height: int = 380) -> go.Figure:
    """统一图表主题与布局。"""
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#c3cedb", size=13),
        margin=dict(l=50, r=20, t=36, b=42),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        hovermode="x unified",
    )
    fig.update_xaxes(gridcolor="#1d2936", zerolinecolor="#1d2936")
    fig.update_yaxes(gridcolor="#1d2936", zerolinecolor="#1d2936")
    return fig


def plot_temperature_curve(
    profile, height: int = 400, phase_bands: list | None = None
) -> go.Figure:
    """绘制温度-时间曲线，按阶段着色；可选标注相变温度区间。"""
    fig = go.Figure()
    phase_colors = {"升温": "#ff7a1a", "保温": "#ffb84d", "冷却": "#4da3ff"}
    phase = np.asarray(profile["阶段"], dtype=str)
    t = np.asarray(profile["时间/min"], dtype=float)
    temp = np.asarray(profile["温度/℃"], dtype=float)

    for name, color in phase_colors.items():
        mask = phase == name
        if mask.any():
            fig.add_trace(
                go.Scatter(
                    x=t[mask],
                    y=temp[mask],
                    mode="lines",
                    name=f"{name}阶段",
                    line=dict(color=color, width=3),
                )
            )

    # 相变温度区间（实验数据支持的区间，用半透明色带标注）
    band_colors = {"铁素体": "#7fd4ff", "珠光体": "#9be08a", "贝氏体": "#f5c96b", "马氏体": "#ff9a7a"}
    for band in phase_bands or []:
        name, low, high = band[0], float(band[1]), float(band[2])
        fig.add_hrect(
            y0=low,
            y1=high,
            fillcolor=band_colors.get(name, "#ffffff"),
            opacity=0.12,
            line_width=0,
            annotation_text=f"{name}区",
            annotation_position="top left",
            annotation_font_size=11,
        )
    fig.update_layout(title="温度 - 时间曲线（演示）")
    return _style_fig(fig, height)


def plot_cooling_comparison(curves: dict, height: int = 420) -> go.Figure:
    """绘制多条冷却对比曲线（演示数据）。"""
    fig = go.Figure()
    for name, profile in curves.items():
        t = np.asarray(profile["时间/min"], dtype=float)
        temp = np.asarray(profile["温度/℃"], dtype=float)
        fig.add_trace(
            go.Scatter(x=t, y=temp, mode="lines", name=name, line=dict(width=3))
        )
    fig.update_layout(title="不同冷却方式温度曲线对比（演示）")
    return _style_fig(fig, height)


def markdown_table(rows: list[dict], columns: list[str] | None = None) -> str:
    """把字典列表渲染成 Markdown 表格字符串（不依赖 pandas）。

    空值统一显示为“—”，便于直观看到“无数据/待核验”字段。
    """
    if not rows:
        return ""
    cols = columns or list(rows[0].keys())
    header = "| " + " | ".join(str(c) for c in cols) + " |"
    sep = "| " + " | ".join("---" for _ in cols) + " |"
    lines = [header, sep]
    for row in rows:
        cells = []
        for c in cols:
            v = row.get(c, "")
            if v is None or str(v).strip() == "":
                v = "—"
            cells.append(str(v).replace("|", "\\|"))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def plot_curve_overlay(
    curves: dict, title: str = "温度 - 时间曲线对比", height: int = 420
) -> go.Figure:
    """绘制多条温度曲线对比图（不同方案使用不同颜色）。"""
    fig = go.Figure()
    for name, profile in curves.items():
        t = np.asarray(profile["时间/min"], dtype=float)
        temp = np.asarray(profile["温度/℃"], dtype=float)
        fig.add_trace(
            go.Scatter(x=t, y=temp, mode="lines", name=name, line=dict(width=2.6))
        )
    fig.update_layout(title=title)
    return _style_fig(fig, height)

"""分析报告页面：基于已完成模拟生成可导出的报告。"""

import streamlit as st

from core import report_data, report_generator
from core.visualization import apply_global_css


st.set_page_config(page_title="分析报告 · HeatMind AI", page_icon="📄", layout="wide")
apply_global_css()

st.title("分析报告")
st.caption("基于已完成的模拟结果生成结构完整、可导出的热处理分析报告。")


def _as_scheme(result: dict) -> dict:
    return {
        "名称": "当前模拟",
        "材料牌号": "45",
        "加热温度": result["heating_temp"],
        "保温时间": result["holding_time"],
        "环境温度": result["env_temp"],
        "冷却模式": result["mode"],
        "冷却方式": result["cooling_method"],
        "冷却速率": result["cooling_rate"],
        "创建时间": "",
        "结果": result,
    }


schemes = st.session_state.get("hm_schemes", [])
result = st.session_state.get("hm_result")
options = [s["名称"] for s in schemes]
if result is not None:
    options.append("当前模拟")

if not options:
    st.info("请先在“工艺模拟”页运行一次模拟，或在“方案对比”页保存方案，再回到本页生成报告。")
    st.stop()

choice = st.selectbox("报告来源", options)
if choice == "当前模拟":
    scheme = _as_scheme(result)
else:
    scheme = next(s for s in schemes if s["名称"] == choice)

data = report_data.collect(scheme)

st.markdown("### 当前方案摘要")
c1, c2, c3 = st.columns(3)
c1.metric("加热温度", f'{data["加热温度"]} ℃')
c2.metric("保温时间", f'{data["保温时间"]} min')
c3.metric(
    "冷却速率",
    f'{data["冷却速率"]} ℃/s' if data["冷却速率"] is not None else (data["冷却方式"] or "—"),
)

col_local, col_ai = st.columns([1, 1])
with col_local:
    if st.button("生成本地报告", type="primary"):
        st.session_state["hm_md"] = report_generator.generate_local(data)
        st.session_state["hm_pdf"] = report_generator.export_pdf(data)
        st.session_state["hm_data"] = data
        st.session_state.pop("hm_ai", None)
        st.session_state.pop("hm_ai_status", None)
with col_ai:
    if st.button("生成 AI 辅助报告（可选）"):
        text, status = report_generator.generate_ai(data)
        st.session_state["hm_ai"] = text
        st.session_state["hm_ai_status"] = status

md = st.session_state.get("hm_md")
if md:
    st.markdown("---")
    st.markdown("### 报告预览")
    st.markdown(md)
    st.download_button(
        "下载 Markdown",
        md,
        file_name=f"HeatMind_{data['方案名称']}_报告.md",
        mime="text/markdown",
    )
    pdf = st.session_state.get("hm_pdf")
    if pdf:
        st.download_button(
            "下载 PDF",
            pdf,
            file_name=f"HeatMind_{data['方案名称']}_报告.pdf",
            mime="application/pdf",
        )

ai_text = st.session_state.get("hm_ai")
ai_status = st.session_state.get("hm_ai_status")
if ai_status:
    if ai_text:
        st.markdown("### AI 辅助报告")
        st.info(ai_status)
        st.markdown(ai_text)
    else:
        st.warning(ai_status)

st.caption("本地报告始终可用；AI 报告仅在点击按钮时调用外部接口，核心模拟不依赖 AI。")

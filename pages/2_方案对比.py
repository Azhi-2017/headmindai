"""方案对比页面：保存、比较多个 45 钢热处理方案。"""

import streamlit as st

from core import (
    data_manager,
    microstructure,
    phase_analysis,
    result_comparison,
    scheme_manager,
    simulation_engine,
)
from core.visualization import (
    apply_global_css,
    demo_badge,
    markdown_table,
    plot_curve_overlay,
    render_card,
)


st.set_page_config(page_title="方案对比 · HeatMind AI", page_icon="📊", layout="wide")
apply_global_css()

st.title("方案对比")
st.caption("保存并比较多个 45 钢热处理方案（最多 4 个），对比工艺、温度曲线、相变判读与组织性能。")

if "hm_schemes" not in st.session_state:
    st.session_state["hm_schemes"] = []

left, right = st.columns([0.9, 1.8], gap="large")

with left:
    st.markdown("### 新建 / 修改方案")
    name = st.text_input("方案名称", value="")
    materials = data_manager.load_materials()
    material_name = st.selectbox("材料案例", [m["名称"] for m in materials])
    material = next(m for m in materials if m["名称"] == material_name)
    heating_temp = st.slider("加热温度 / ℃", 700, 1000, 850, step=10)
    holding_time = st.slider("保温时间 / 分钟", 10, 180, 60, step=5)
    env_temp = st.slider("环境温度 / ℃", 10, 40, 25, step=1)
    mode = st.radio("冷却模式", ["实验数据模式", "自由演示模式"], horizontal=True)

    cooling_rate = None
    cooling_method = None
    if mode == "实验数据模式":
        rates = phase_analysis.available_cooling_rates(material["名称"])
        if rates:
            cooling_rate = st.selectbox("论文实验冷却速率 / (℃/s)", rates)
        else:
            st.warning(f"{material['名称']} 暂无已核验 CCT 实验数据，请使用自由演示模式。")
            cooling_rate = None
    else:
        cooling_method = st.selectbox("冷却方式（教学情景）", ["炉冷", "空冷", "油冷", "水冷"])

    if st.button("保存方案", type="primary"):
        if not name.strip():
            st.error("请先填写方案名称。")
        else:
            result = simulation_engine.run_simulation(
                heating_temp=heating_temp,
                holding_time=holding_time,
                env_temp=env_temp,
                mode=mode,
                material=material,
                cooling_rate=cooling_rate,
                cooling_method=cooling_method,
            )
            scheme = scheme_manager.build_scheme(
                name,
                {
                    "heating_temp": heating_temp,
                    "holding_time": holding_time,
                    "env_temp": env_temp,
                    "mode": mode,
                    "cooling_rate": cooling_rate,
                    "cooling_method": cooling_method,
                },
                result,
                material=material,
            )
            st.session_state["hm_schemes"], msg = scheme_manager.upsert(
                st.session_state["hm_schemes"], scheme
            )
            st.success(msg)

    st.markdown("### 已保存方案")
    schemes = st.session_state["hm_schemes"]
    if not schemes:
        st.info("暂无方案，请在上方填写参数并保存。")
    else:
        for s in list(schemes):
            c1, c2 = st.columns([3, 1])
            rate_text = (
                f"{s['冷却速率']} ℃/s" if s["冷却速率"] is not None else f"{s['冷却方式']}"
            )
            c1.markdown(f"**{s['名称']}** · {s['冷却模式']} · {rate_text}")
            if c2.button("删除", key=f"del_{s['名称']}"):
                st.session_state["hm_schemes"], _ = scheme_manager.remove(
                    st.session_state["hm_schemes"], s["名称"]
                )
                st.rerun()

with right:
    schemes = st.session_state["hm_schemes"]
    if len(schemes) < 2:
        st.info("保存至少两个方案后，这里会显示对比结果。")
        st.markdown("### 组织变化示意")
        st.markdown(microstructure.gallery_html(), unsafe_allow_html=True)
        st.caption(microstructure.disclaimer())
    else:
        names = [s["名称"] for s in schemes]
        selected = st.multiselect("选择要对比的方案（2–4 个）", names, default=names[:4])
        selected_schemes = [s for s in schemes if s["名称"] in selected]

        if len(selected_schemes) < 2:
            st.info("请选择至少两个方案进行对比。")
        else:
            st.markdown("### 工艺参数对比")
            st.markdown(
                markdown_table(result_comparison.comparison_table(selected_schemes))
            )

            st.markdown("### 温度 - 时间曲线对比")
            curves = {s["名称"]: s["结果"]["profile"] for s in selected_schemes}
            st.plotly_chart(plot_curve_overlay(curves))
            st.markdown(
                f'<div style="margin:6px 0 4px;">{demo_badge()}</div>', unsafe_allow_html=True
            )
            for s in selected_schemes:
                st.caption(f"{s['名称']}：{s['结果']['curve_label']}")

            st.markdown("### CCT 相变判读对比")
            st.markdown(
                markdown_table(result_comparison.phase_comparison_table(selected_schemes))
            )
            st.caption("支持=实验数据支持出现该相变；可能=根据当前数据可能出现；不足=当前数据不足以判断；示意(无实验)=自由演示模式无实验数据。")

            st.markdown("### 组织变化示意")
            st.markdown(microstructure.gallery_html(), unsafe_allow_html=True)
            st.caption(microstructure.disclaimer())

            st.markdown("### 性能趋势（定性）")
            for s in selected_schemes:
                notes = result_comparison.performance_notes(s)
                render_card(
                    s["名称"],
                    f"可能组织：{notes['可能组织']}<br>"
                    f"性能影响：{notes['性能影响']}<br>"
                    f"定量判断：{notes['定量判断']}",
                )

            st.markdown("### 对比结论")
            st.markdown(result_comparison.comparison_conclusion(selected_schemes))

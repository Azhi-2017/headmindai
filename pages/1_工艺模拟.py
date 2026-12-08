"""工艺模拟页面：热处理参数设置、温度曲线与 CCT 相变判读。"""

import streamlit as st

from core import data_manager, phase_analysis, simulation_engine
from core.report import generate_report
from core.three_d import build_3d_html
from core.visualization import (
    apply_global_css,
    demo_badge,
    markdown_table,
    plot_temperature_curve,
    render_card,
)


st.set_page_config(page_title="工艺模拟 · HeatMind AI", page_icon="🔥", layout="wide")
apply_global_css()

st.title("工艺模拟")
st.caption("设置热处理参数，查看温度曲线，并依据已核验的 CCT 实验数据进行教学级相变判读。")

materials = data_manager.load_materials()

left, right = st.columns([0.95, 1.75], gap="large")

with left:
    st.markdown("### 工艺参数设置")
    material_name = st.selectbox("材料案例", [m["名称"] for m in materials])
    material = next(m for m in materials if m["名称"] == material_name)
    st.markdown(
        f"**{material['名称']}**（{material['牌号']}，{material['标准']}）\n\n"
        f"{material['热处理说明']}\n\n成分核验状态：{material['成分核验状态']}"
    )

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
            st.markdown(
                '<div class="hm-note">冷却速率取自已核验论文，曲线为据此重建的理想化路径，非原始实验温度记录。</div>',
                unsafe_allow_html=True,
            )
        else:
            st.warning(f"{material['名称']} 暂无已核验 CCT 实验数据，实验数据模式不可用，请使用自由演示模式。")
            cooling_rate = None
    else:
        cooling_method = st.selectbox("冷却方式（教学情景）", ["炉冷", "空冷", "油冷", "水冷"])
        st.markdown(
            '<div class="hm-note">自由演示模式使用简化牛顿冷却模型，k 为演示用系数，未经过实验标定。</div>',
            unsafe_allow_html=True,
        )

    if material["key"] != "6061":
        st.markdown(
            '<div class="hm-note">钢材是否完全奥氏体化需结合具体成分与加热条件判断，本系统不据此下结论。</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="hm-note">6061 铝合金热处理为固溶+时效，本阶段仅做冷却快慢的教学示意。</div>',
            unsafe_allow_html=True,
        )

    st.write("")
    if st.button("开始模拟", type="primary"):
        result = simulation_engine.run_simulation(
            heating_temp=heating_temp,
            holding_time=holding_time,
            env_temp=env_temp,
            mode=mode,
            material=material,
            cooling_rate=cooling_rate,
            cooling_method=cooling_method,
        )
        st.session_state["hm_result"] = result
        st.session_state["hm_nonce"] = st.session_state.get("hm_nonce", 0) + 1

with right:
    result = st.session_state.get("hm_result")
    if result is None:
        st.info("👈 设置参数并点击“开始模拟”，右侧将显示 3D 动画、温度曲线与相变判读。")
        render_card("相变判读（占位）", "完成模拟后，这里将展示 CCT 相变区间判读。")
        render_card("科学说明（占位）", "完成模拟后，这里将解释冷却条件对组织转变的影响。")
    else:
        cur_material = next((m for m in materials if m["名称"] == result["材料名称"]), materials[0])
        visual_method = (
            result["cooling_method"]
            if result["mode"] == "自由演示模式"
            else simulation_engine.visual_method_for_rate(result["cooling_rate"] or 1.0)
        )
        cooling_label = (
            result["cooling_method"]
            if result["mode"] == "自由演示模式"
            else (f"实验 {result['cooling_rate']} ℃/s" if result["cooling_rate"] is not None else "无实验数据")
        )
        html = build_3d_html(
            {
                "heating_temp": result["heating_temp"],
                "holding_time": result["holding_time"],
                "env_temp": result["env_temp"],
                "cooling_method": visual_method,
                "cooling_label": cooling_label,
                "workpiece_shape": cur_material.get("形状", "cylinder"),
                "auto_start": True,
            },
            nonce=str(st.session_state.get("hm_nonce", 0)),
        )
        st.iframe(html, height=600)
        st.caption("3D 工件颜色仅为温度阶段的视觉表达，不代表真实三维温度场。")

        m1, m2, m3 = st.columns(3)
        m1.metric("材料", result["材料名称"])
        m2.metric("加热 / 保温", f'{result["heating_temp"]}℃ / {result["holding_time"]}min')
        m3.metric("冷却", cooling_label)

        st.markdown(f'<div style="margin:8px 0 4px;">{demo_badge()}</div>', unsafe_allow_html=True)
        st.plotly_chart(plot_temperature_curve(result["profile"], phase_bands=result["bands"]))
        st.caption(f"曲线类型：{result['curve_label']}")

        c1, c2, c3 = st.columns(3)
        with c1:
            body = (
                f"材料：{result['材料名称']}<br>"
                f"加热温度：{result['heating_temp']} ℃<br>"
                f"保温时间：{result['holding_time']} min<br>"
                f"冷却模式：{result['mode']}<br>"
                f"冷却速率：{result['cooling_rate'] if result['cooling_rate'] is not None else '—'} ℃/s<br>"
                f"数据来源：{result['sources'][0] if result['sources'] else '—'}"
            )
            render_card("工艺信息", body)
        with c2:
            if result["phase_rows"] and any(r["状态"] != "当前数据不足以判断" for r in result["phase_rows"]):
                body = markdown_table(result["phase_rows"], columns=["相变", "状态", "开始(℃)", "结束(℃)"])
            else:
                body = result["science_notes"][0]
            render_card("相变判读", body)
        with c3:
            render_card("科学说明", "<br>".join(result["science_notes"]))

        for w in result["warnings"]:
            st.warning(w)
        if result["sources"]:
            st.caption(" · ".join(result["sources"]))

        st.write("")
        with st.expander("生成分析报告（本地模板，不调用外部 AI）"):
            if result["phase_rows"]:
                phase_lines = [
                    f"{r['相变']}：{r['状态']}（{r['开始(℃)']}–{r['结束(℃)']}℃）"
                    if r["开始(℃)"] != "" or r["结束(℃)"] != ""
                    else f"{r['相变']}：{r['状态']}"
                    for r in result["phase_rows"]
                ]
            else:
                phase_lines = result["science_notes"]
            report = generate_report(
                {
                    "材料信息": [f"{result['材料名称']}（{result['材料牌号']}，{result['材料标准']}）"],
                    "工艺参数": [
                        f"加热温度 {result['heating_temp']} ℃",
                        f"保温时间 {result['holding_time']} min",
                        f"环境温度 {result['env_temp']} ℃",
                    ],
                    "冷却条件": [
                        f"冷却模式 {result['mode']}",
                        f"冷却速率 {result['cooling_rate'] if result['cooling_rate'] is not None else '—'} ℃/s",
                    ],
                    "温度分析": [result["curve_label"]],
                    "相变判读": phase_lines,
                    "组织变化": result["science_notes"][:1],
                    "性能趋势": ["定性教学解释，不输出精确硬度/强度数值。"],
                    "数据来源": result["sources"],
                    "模型假设与局限": result["science_notes"],
                }
            )
            st.markdown(report)
            st.download_button("下载 Markdown 报告", report, file_name="HeatMind_报告.md", mime="text/markdown")

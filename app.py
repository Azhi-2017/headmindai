"""HeatMind AI 首页。

金属材料热处理工艺模拟与组织性能可视化系统 —— 交互式热处理虚拟实验室。
"""

import streamlit as st

from core.visualization import apply_global_css, render_card


st.set_page_config(
    page_title="HeatMind AI · 热处理虚拟实验室", page_icon="🔥", layout="wide"
)
apply_global_css()

# 顶部 Hero 区域
st.markdown(
    """
    <div class="hm-hero">
      <div class="hm-title">HeatMind AI</div>
      <div class="hm-sub">金属材料热处理工艺模拟与组织性能可视化系统</div>
      <div class="hm-slogan">让热处理过程可视化，让材料组织变化可理解。</div>
      <div style="margin-top:22px;">
        <span class="hm-tag">交互式热处理虚拟实验室</span>
        <span class="hm-tag" style="margin-left:8px;">v1.0 Prototype</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.write("")
col_a, col_b, col_c = st.columns(3)
with col_a:
    st.page_link("pages/1_工艺模拟.py", label="进入工艺模拟 →", icon="🔥")
with col_b:
    st.page_link("pages/2_方案对比.py", label="进入方案对比 →", icon="📊")
with col_c:
    st.page_link("pages/3_系统介绍.py", label="了解系统 →", icon="ℹ️")

st.write("")
st.subheader("核心功能")

c1, c2, c3 = st.columns(3)
with c1:
    render_card(
        "🔥 3D 工艺模拟",
        "调整加热温度、保温时间与冷却方式，通过三维工件动画观察加热、保温与冷却过程。",
    )
with c2:
    render_card("📊 方案对比", "对比炉冷、空冷、油冷、水冷四种冷却方式的温度曲线差异。")
with c3:
    render_card("🧪 组织与性能可视化", "后续版本将展示组织转变与性能趋势，当前为占位展示。")

st.write("")
st.caption(
    "版本：v1.0 Prototype · 本阶段为教学模拟原型，3D 动画与曲线均为界面演示数据，"
    "不构成真实实验数据或可靠材料性能预测。"
)

"""系统介绍页面。"""

import streamlit as st

from core.visualization import apply_global_css, render_card


st.set_page_config(page_title="系统介绍 · HeatMind AI", page_icon="ℹ️", layout="wide")
apply_global_css()

st.title("系统介绍")
st.caption("HeatMind AI · 金属材料热处理工艺模拟与组织性能可视化系统")

st.markdown("## 项目背景")
st.markdown(
    "热处理是材料加工的关键环节，但其过程往往“看不见、摸不着”。"
    "本项目面向材料科学与工程专业学生，把加热、保温、冷却过程与组织、性能变化以可视化方式呈现，"
    "帮助学生建立直观认识。"
)

st.markdown("## 项目目的")
st.markdown(
    "提供一个交互式热处理虚拟实验室，让用户通过调整工艺参数，观察同一预设钢材在不同热处理工艺下的动态变化，"
    "理解工艺与材料组织、性能之间的关系。"
)

st.markdown("## 核心功能")
c1, c2, c3 = st.columns(3)
with c1:
    render_card("3D 工艺模拟", "设置加热温度、保温时间与冷却方式，通过三维工件动画观察全过程。")
with c2:
    render_card("方案对比", "横向对比四种冷却方式的温度曲线与过程差异。")
with c3:
    render_card("组织与性能可视化", "后续版本展示组织转变与性能趋势，当前为占位。")

st.markdown("## 技术架构")
st.markdown(
    "后端与主界面：Python · Streamlit · NumPy · Pandas · Plotly。\n\n"
    "3D 展示：Three.js · JavaScript · HTML · CSS，通过 Streamlit 的 HTML 组件嵌入主界面；"
    "Python 负责传入工艺参数，JavaScript 负责渲染与播放动画，两者相互独立。"
)

st.markdown("## 热处理基本流程")
steps = [
    ("① 加热", "将工件加热到目标温度，使组织发生奥氏体化等转变。"),
    ("② 保温", "在目标温度保持一定时间，使温度与组织均匀化。"),
    ("③ 冷却", "按不同冷速冷却，得到不同的室温组织与性能。"),
]
for title, desc in steps:
    render_card(title, desc)

st.markdown("## 后续开发规划")
plans = [
    "引入经校验的热处理温度场与组织转变模型。",
    "组织演变与性能趋势的可视化。",
    "TTT / CCT 曲线的解读辅助。",
    "AI 分析与工艺建议（后续接入）。",
    "扩展更多材料与工艺参数。",
]
for item in plans:
    st.markdown(f"- {item}")

st.markdown("## 数据与声明")
st.warning(
    "当前版本是教学模拟原型，不替代专业材料仿真软件和真实实验。"
    "3D 动画与曲线均为界面演示数据，不构成真实实验数据或可靠材料性能预测。"
)

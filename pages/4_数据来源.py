"""数据来源页面：展示 45 钢材料信息、实验数据与对应出处。"""

import streamlit as st

from core import data_manager
from core.visualization import apply_global_css, markdown_table


st.set_page_config(page_title="数据来源 · HeatMind AI", page_icon="📚", layout="wide")
apply_global_css()

st.title("数据来源")
st.caption("45 钢可溯源科学数据：材料信息、实验数据及对应出处。")

material = data_manager.load_material()

st.markdown("## 材料信息")
st.markdown(
    f"**{material['材料名称']}**（牌号：{material['牌号']}）\n\n"
    f"标准：{material['标准']}\n\n"
    f"{material['说明']}"
)

# 化学成分标准范围
comp_rows = []
for element, info in material["化学成分_标准范围"].items():
    comp_rows.append(
        {
            "元素": element,
            "范围": info["范围"],
            "单位": info["单位"],
            "来源": info["来源"],
            "核验状态": info["核验状态"],
        }
    )
st.markdown("### 化学成分标准范围")
st.markdown(markdown_table(comp_rows))
st.caption("以上为 GB/T 699—2015 规定范围，不代表任意 45 钢试样的实测成分。")

st.markdown("## 可选材料成分（扩展材料）")
ext_rows = []
for m in data_manager.load_materials():
    if m["key"] == "45":
        continue
    comp = "；".join(f"{k} {v}" for k, v in m["成分范围"].items())
    ext_rows.append(
        {
            "名称": m["名称"],
            "牌号": m["牌号"],
            "标准": m["标准"],
            "成分范围": comp,
            "核验状态": m["成分核验状态"],
            "CCT数据": "有" if m["支持CCT判读"] else "暂无",
        }
    )
st.markdown(markdown_table(ext_rows))
st.caption("扩展材料的成分范围为标准规定值，待人工核对标准原文；除 45 钢外暂无已核验 CCT 实验数据。")

st.markdown("## 数据来源清单")
registry = data_manager.load_source_registry()
st.markdown(
    markdown_table(
        registry,
        columns=[
            "编号",
            "名称",
            "作者或机构",
            "年份",
            "DOI或链接",
            "页码/表/图",
            "核验状态",
        ],
    )
)

st.markdown("## CCT 相变温度数据")
cct_rows = data_manager.load_cct()
st.markdown(markdown_table(cct_rows))
st.caption("数值为空的单元格表示尚未从原始论文录入；不填 0，不自行补全。")

st.markdown("## 热处理工艺参考条件")
ht_rows = data_manager.load_heat_treatment_reference()
st.markdown(markdown_table(ht_rows))

st.warning(
    "当前数据体系以“可溯源、可核验”为原则："
    "未被来源明确报告的数值一律留空并标“待核验”，等待人工从原始论文或标准原文转录。"
)

# HeatMind AI

金属材料热处理工艺模拟与组织性能可视化系统 —— 交互式热处理虚拟实验室。

让热处理过程可视化，让材料组织变化可理解。

本项目是《人工智能通识与数字素养》课程小组项目，面向材料科学与工程专业学生。
研究的是同一种预设钢材在不同热处理工艺下的变化，不是材料选型系统。

## 运行方法

建议使用虚拟环境：

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

也可以直接在当前 Python 环境安装依赖后运行：

```bash
pip install -r requirements.txt
streamlit run app.py
```

启动后，浏览器打开 http://localhost:8501 即可访问。

## AI 辅助报告（可选）

本地报告始终可用，不需要任何 API。如需启用“AI 辅助报告”，复制 `.env.example` 为 `.env`
并填入 `HEATMIND_AI_API_KEY`、`HEATMIND_AI_BASE_URL`、`HEATMIND_AI_MODEL`
（任意 OpenAI 兼容接口）。`.env` 已加入 `.gitignore`，请勿提交或写入源码。
未配置时，AI 按钮会提示尚未配置，其余功能不受影响。

## 3D 说明

3D 工件动画由 Three.js 渲染，通过 Streamlit 的 HTML 组件嵌入。首次加载需要联网获取 Three.js CDN 资源；
若网络不可用，3D 区域会显示“3D 引擎加载失败”提示，其余页面仍可正常使用。

## 项目结构

```text
HeatMind-AI/
├── app.py                     # 首页
├── requirements.txt           # 依赖清单
├── README.md
├── pages/
│   ├── 1_工艺模拟.py           # 参数设置与 3D 动画模拟
│   ├── 2_方案对比.py           # 冷却方式对比
│   └── 3_系统介绍.py           # 项目介绍
├── core/
│   ├── __init__.py
│   ├── simulation.py          # 模拟与占位函数
│   ├── visualization.py       # 图表与主题
│   └── three_d.py             # 3D 页面嵌入
├── data/
│   ├── __init__.py
│   └── sample_data.py         # 示例数据
├── visualization_3d/
│   ├── model.html             # 3D 展示页面
│   ├── animation.js           # 3D 动画逻辑
│   └── style.css              # 3D 展示区域样式
└── assets/
    └── images/                # 本地图片资源目录
```

## 第一阶段已完成

- 科技感首页（名称、简介、功能入口、版本号）。
- 3D 金属圆柱工件（可拖动旋转、滚轮缩放、响应式适配）。
- 加热 / 保温 / 冷却三阶段动画，工件颜色随温度变化，含发光与蒸汽粒子效果。
- 动画控制：开始、暂停、继续、重置，并显示阶段、温度、进度、冷却方式。
- 工艺模拟页面左右分栏，参数传入 3D 页面并自动播放。
- 方案对比页面（四种冷却方式、温度曲线对比、动画差异说明）。
- 系统介绍页面（背景、目的、功能、技术架构、热处理流程、后续规划）。

## 暂未完成（后续阶段）

- 真实的热处理数值模型与组织转变模型。
- TTT / CCT 曲线计算与自动判读。
- 真实三维温度场求解与原子级组织动画。
- 组织与性能趋势的定量可视化。
- 多种钢材数据库、大模型 API 接入与 AI 自动报告。

## 数据声明

本阶段所有 3D 动画与曲线均为界面演示数据，仅用于展示界面布局与交互流程，
不构成真实实验数据或可靠材料性能预测，也不代表真实温度场或原子级组织模拟。

"""3D 可视化嵌入模块。

读取 visualization_3d 目录下的 model.html、style.css 与 animation.js，
将 CSS 与 JavaScript 内联进 HTML，并把 Python 传入的工艺参数注入 3D 页面，
供 Streamlit 的 HTML 组件直接嵌入展示。
"""

from __future__ import annotations

import json
from pathlib import Path


_BASE = Path(__file__).resolve().parent.parent
_V3D_DIR = _BASE / "visualization_3d"

DEFAULT_PARAMS = {
    "heating_temp": 850,
    "holding_time": 60,
    "cooling_method": "空冷",
    "env_temp": 25,
    "cooling_label": "",
    "workpiece_shape": "cylinder",
    "auto_start": False,
}


def build_3d_html(params: dict | None = None, nonce: str = "") -> str:
    """生成可直接嵌入 Streamlit 的 3D 展示 HTML。"""
    merged = dict(DEFAULT_PARAMS)
    if params:
        merged.update(params)

    model = (_V3D_DIR / "model.html").read_text(encoding="utf-8")
    css = (_V3D_DIR / "style.css").read_text(encoding="utf-8")
    js = (_V3D_DIR / "animation.js").read_text(encoding="utf-8")

    # 注入参数（替换模型页中的占位符）
    params_json = json.dumps(merged, ensure_ascii=False)
    html = model.replace("__HM_PARAMS__", params_json)

    # 内联样式与脚本，保证 Streamlit iframe 内无需额外静态服务即可加载
    html = html.replace(
        '<link rel="stylesheet" href="style.css">', f"<style>{css}</style>"
    )
    html = html.replace(
        '<script src="animation.js"></script>', f"<script>{js}</script>"
    )
    # 本地 Three.js（离线可用）；vendor 缺失时保留 CDN
    three_file = _V3D_DIR / "vendor" / "three.min.js"
    orbit_file = _V3D_DIR / "vendor" / "OrbitControls.js"
    if three_file.exists():
        html = html.replace(
            '<script src="https://cdn.jsdelivr.net/npm/three@0.147.0/build/three.min.js"></script>',
            f"<script>{three_file.read_text(encoding='utf-8')}</script>",
        )
    if orbit_file.exists():
        html = html.replace(
            '<script src="https://cdn.jsdelivr.net/npm/three@0.147.0/examples/js/controls/OrbitControls.js"></script>',
            f"<script>{orbit_file.read_text(encoding='utf-8')}</script>",
        )
    if nonce:
        html += f"\n<!-- hm-nonce {nonce} -->"
    return html

"""金属组织教学示意图（原创矢量示意，非真实金相照片）。"""

from __future__ import annotations


# 四类组织的原创简化 SVG 示意，风格统一、视觉可区分
_SCHEMATICS = {
    "铁素体": (
        '<svg viewBox="0 0 260 160" width="100%" xmlns="http://www.w3.org/2000/svg">'
        '<rect width="260" height="160" fill="#f0f3f7"/>'
        '<g fill="none" stroke="#8d9aa8" stroke-width="2">'
        '<polygon points="16,20 84,12 116,58 66,108 14,88"/>'
        '<polygon points="84,12 166,16 188,66 142,112 116,58"/>'
        '<polygon points="166,16 244,28 238,92 188,66"/>'
        '<polygon points="116,58 142,112 128,142 52,138 66,108"/>'
        '<polygon points="142,112 188,66 238,92 222,144 128,142"/>'
        '</g>'
        '<text x="130" y="154" font-size="12" fill="#55606d" text-anchor="middle">铁素体 · 等轴晶粒</text></svg>'
    ),
    "珠光体": (
        '<svg viewBox="0 0 260 160" width="100%" xmlns="http://www.w3.org/2000/svg">'
        '<rect width="260" height="160" fill="#f0f3f7"/>'
        '<rect x="35" y="28" width="190" height="100" rx="6" fill="#dde3eb"/>'
        '<g fill="#3c4854">'
        '<rect x="50" y="28" width="7" height="100"/>'
        '<rect x="78" y="28" width="7" height="100"/>'
        '<rect x="106" y="28" width="7" height="100"/>'
        '<rect x="134" y="28" width="7" height="100"/>'
        '<rect x="162" y="28" width="7" height="100"/>'
        '<rect x="190" y="28" width="7" height="100"/>'
        '</g>'
        '<text x="130" y="154" font-size="12" fill="#55606d" text-anchor="middle">珠光体 · 片层结构</text></svg>'
    ),
    "贝氏体": (
        '<svg viewBox="0 0 260 160" width="100%" xmlns="http://www.w3.org/2000/svg">'
        '<rect width="260" height="160" fill="#f0f3f7"/>'
        '<g stroke="#3c4854" stroke-width="3" stroke-linecap="round">'
        '<line x1="36" y1="126" x2="104" y2="34"/>'
        '<line x1="50" y1="126" x2="118" y2="50"/>'
        '<line x1="66" y1="126" x2="132" y2="68"/>'
        '<line x1="120" y1="126" x2="158" y2="30"/>'
        '<line x1="136" y1="126" x2="174" y2="54"/>'
        '<line x1="182" y1="126" x2="212" y2="38"/>'
        '<line x1="196" y1="126" x2="226" y2="62"/>'
        '</g>'
        '<text x="130" y="154" font-size="12" fill="#55606d" text-anchor="middle">贝氏体 · 针状</text></svg>'
    ),
    "马氏体": (
        '<svg viewBox="0 0 260 160" width="100%" xmlns="http://www.w3.org/2000/svg">'
        '<rect width="260" height="160" fill="#d7dce3"/>'
        '<g stroke="#222c36" stroke-width="3">'
        '<line x1="22" y1="128" x2="126" y2="26"/>'
        '<line x1="50" y1="136" x2="154" y2="36"/>'
        '<line x1="104" y1="138" x2="210" y2="30"/>'
        '<line x1="148" y1="138" x2="244" y2="50"/>'
        '<line x1="34" y1="96" x2="150" y2="92"/>'
        '<line x1="160" y1="90" x2="240" y2="88"/>'
        '</g>'
        '<text x="130" y="154" font-size="12" fill="#1d2731" text-anchor="middle">马氏体 · 板条状</text></svg>'
    ),
}

_INFO = {
    "铁素体": ("α 铁基固溶体，软而塑韧性好", "高温区间缓冷转变", "冷速越慢越易形成"),
    "珠光体": ("铁素体与渗碳体的片层状混合物，强度硬度中等", "中低冷速转变", "冷速适中"),
    "贝氏体": ("针状/羽毛状，强度较高", "中高冷速转变", "冷速较快"),
    "马氏体": ("板条状过饱和固溶体，硬而脆", "快冷（水冷/油冷）转变", "冷速最快"),
}


def gallery_html() -> str:
    """返回四类组织教学示意图的 HTML 卡片。"""
    cards = []
    for name in ("铁素体", "珠光体", "贝氏体", "马氏体"):
        feature, condition, cooling = _INFO[name]
        cards.append(
            f'<div class="hm-card" style="margin-bottom:10px;">'
            f"{_SCHEMATICS[name]}"
            f'<div style="font-size:.86rem;color:#93a3b5;line-height:1.55;">'
            f"<b>{name}</b>：{feature}<br>常见形成条件：{condition}；与冷却关系：{cooling}"
            f"</div></div>"
        )
    return "".join(cards)


def disclaimer() -> str:
    """组织示意免责声明。"""
    return "教学组织示意，不代表本次模拟工件的真实金相组织，也不构成微观组织定量模拟。"

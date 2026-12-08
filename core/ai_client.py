"""AI 调用接口（可选，可替换模型服务）。

API 密钥仅从环境变量或本地 .env 文件读取，不写入源码、不显示在页面。
"""

from __future__ import annotations

import os
from pathlib import Path


_ENV_KEYS = ("HEATMIND_AI_API_KEY", "HEATMIND_AI_BASE_URL", "HEATMIND_AI_MODEL")


def _load_dotenv() -> None:
    """读取项目根目录 .env（key=value），不覆盖已存在的环境变量。"""
    path = Path(__file__).resolve().parent.parent / ".env"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


def load_config() -> dict:
    """读取 AI 配置。"""
    _load_dotenv()
    return {
        "api_key": os.getenv("HEATMIND_AI_API_KEY", "").strip(),
        "base_url": os.getenv("HEATMIND_AI_BASE_URL", "").strip().rstrip("/"),
        "model": os.getenv("HEATMIND_AI_MODEL", "").strip(),
    }


def is_configured(config: dict) -> bool:
    """是否已配置可用的 AI 接口。"""
    return bool(config["api_key"] and config["base_url"] and config["model"])


def chat(config: dict, system: str, user: str) -> str:
    """调用 OpenAI 兼容的 chat/completions 接口。"""
    import requests

    resp = requests.post(
        f"{config['base_url']}/chat/completions",
        headers={"Authorization": f"Bearer {config['api_key']}"},
        json={
            "model": config["model"],
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.2,
        },
        timeout=90,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]

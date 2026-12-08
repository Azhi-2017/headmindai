"""数据管理模块：读取 45 钢科学数据文件。

使用标准库 json 与 csv 读取，避免运行时依赖 pandas，
保证数据可被 Python 正常读取且不引入额外依赖。
所有数据以“可溯源”为原则，缺失字段保持空值或“待核验”。
"""

from __future__ import annotations

import csv
import json
from pathlib import Path


_BASE = Path(__file__).resolve().parent.parent
_DATA_DIR = _BASE / "data"


def _read_json(name: str) -> dict | list:
    """读取 JSON 数据文件。"""
    return json.loads((_DATA_DIR / name).read_text(encoding="utf-8"))


def _read_csv(name: str) -> list[dict]:
    """读取 CSV 数据文件，返回字典列表。"""
    with (_DATA_DIR / name).open("r", encoding="utf-8-sig", newline="") as f:
        return [dict(row) for row in csv.DictReader(f)]


def load_material() -> dict:
    """读取 45 钢材料信息。"""
    return _read_json("material_45.json")


def load_materials() -> list[dict]:
    """读取全部可选材料列表。"""
    return _read_json("materials.json")["材料列表"]


def load_material_by_key(key: str) -> dict | None:
    """按 key 读取单个材料；找不到返回 None。"""
    for material in load_materials():
        if material["key"] == key:
            return material
    return None


def load_source_registry() -> list[dict]:
    """读取数据来源清单。"""
    return _read_json("source_registry.json")


def load_cct() -> list[dict]:
    """读取 CCT 相变温度数据。"""
    return _read_csv("cct_45_static.csv")


def load_heat_treatment_reference() -> list[dict]:
    """读取热处理工艺参考条件。"""
    return _read_csv("heat_treatment_reference.csv")

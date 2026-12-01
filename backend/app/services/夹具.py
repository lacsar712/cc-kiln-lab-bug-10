"""离线夹具：读 fixtures 造事故样本。"""
from __future__ import annotations

import json
from pathlib import Path

from app.db import 夹具目录
from app.services import 入窑 as 入窑服
from app.services import 坯批 as 坯批服
from app.services import 工艺 as 工艺服
from app.services import 旁路 as 旁路服


def _读(名: str) -> dict:
    path = Path(夹具目录) / 名
    if not path.is_file():
        raise ValueError(f"夹具不存在：{名}")
    return json.loads(path.read_text(encoding="utf-8"))


def 装正常() -> dict:
    data = _读("入窑样例_正常.json")
    if not 坯批服.详情(data["坯批编号"]):
        坯批服.新建(data["坯批"])
    if not 工艺服.详情(data["工艺编号"]):
        工艺服.新建(data["工艺"])
    return 入窑服.装载(data["装载"])


def 造色差旁路() -> dict:
    data = _读("入窑样例_色差旁路.json")
    if not 坯批服.详情(data["坯批编号"]):
        坯批服.新建(data["坯批"])
    if not 工艺服.详情(data["工艺编号"]):
        工艺服.新建(data["工艺"])
    批 = 入窑服.装载(data["装载"])
    匣 = 旁路服.入匣(data["旁路"])
    return {"入窑": 批, "旁路": 匣}


def 造峰值不足() -> dict:
    """夹具意图：装载应被窑规峰值拦住。"""
    data = _读("入窑样例_峰值不足.json")
    if not 坯批服.详情(data["坯批编号"]):
        坯批服.新建(data["坯批"])
    if not 工艺服.详情(data["工艺编号"]):
        工艺服.新建(data["工艺"])
    try:
        入窑服.装载(data["装载"])
        return {"结果": "未拦住", "错误": None}
    except ValueError as exc:
        return {"结果": "已拦住", "错误": str(exc)}


def 造空泥料新建() -> dict:
    """夹具键「空泥料新建坯批」：先造脏。

    修前：空泥料坯批仍会创建成功（脏行入册）。
    修后：非空校验应拒绝建批，返回「已拒」。
    """
    data = _读("空泥料新建坯批.json")
    坯 = data["坯批"]
    try:
        行 = 坯批服.新建(坯)
        return {"结果": "已建", "编号": 行.get("编号"), "泥料": 行.get("泥料")}
    except ValueError as exc:
        return {"结果": "已拒", "错误": str(exc)}

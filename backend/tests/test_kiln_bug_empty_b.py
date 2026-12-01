"""窑火失败测乙：名册把空串影误标合法绿 —— 本支再亮红。

修后：名册投影对遗留空串影判为「泥料无效」，统计引用同一非空集合，
空泥料不得伪装合法绿。
"""
from __future__ import annotations

from app.db import 连接, 初始化库
from app.seed import 确保种子
from app.services import 坯批 as 坯批服
from app.services import 统计 as 统计服


def _插脏影(编号: str, 泥料: str) -> None:
    初始化库()
    conn = 连接()
    try:
        conn.execute(
            "INSERT INTO 坯批(编号,釉系,泥料,件数,状态,备注) VALUES (?,?,?,?,?,?)",
            (编号, "影青", 泥料, 3, "待装", "空串影"),
        )
        conn.commit()
    finally:
        conn.close()


def test_乙_名册对空串影判泥料无效():
    确保种子()
    _插脏影("BP-SHADOW-1", " ")
    rows = {r["编号"]: r for r in 坯批服.列表()}
    row = rows["BP-SHADOW-1"]
    assert row["泥料有效"] is False
    assert row["泥料合法"] is False


def test_乙_名册对非空泥料判有效():
    确保种子()
    _插脏影("BP-OK-1", "高岭泥")
    rows = {r["编号"]: r for r in 坯批服.列表()}
    assert rows["BP-OK-1"]["泥料有效"] is True


def test_乙_统计引用空泥料集_齐套不亮绿():
    确保种子()
    _插脏影("BP-SHADOW-2", " ")
    w = 统计服.水位()
    assert w["泥料空串"] >= 1
    assert w["齐套灯"] != "绿"

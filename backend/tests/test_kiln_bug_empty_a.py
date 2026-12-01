"""窑火失败测甲：空泥料坯批仍创建成功 —— 修前本支先亮红。

修后：泥料空串/纯空白须拒建，合法泥料可建且投影标记为有效。
"""
from __future__ import annotations

import pytest

from app.seed import 确保种子
from app.services import 坯批 as 坯批服


def _payload(编号: str, 泥料: str) -> dict:
    return {"编号": 编号, "釉系": "青瓷", "泥料": 泥料, "件数": 5, "备注": "空泥测甲"}


def test_甲_空泥料空串拒建():
    确保种子()
    with pytest.raises(ValueError, match="泥料"):
        坯批服.新建(_payload("BP-A-1", ""))
    assert 坯批服.详情("BP-A-1") is None


def test_甲_空泥料纯空白拒建():
    确保种子()
    with pytest.raises(ValueError, match="泥料"):
        坯批服.新建(_payload("BP-A-2", "   "))
    assert 坯批服.详情("BP-A-2") is None


def test_甲_合法泥料可建且投影有效():
    确保种子()
    row = 坯批服.新建(_payload("BP-A-OK", "高岭泥"))
    assert row["泥料"] == "高岭泥"
    assert row["泥料有效"] is True
    assert row["泥料合法"] is True

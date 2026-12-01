"""争用失败测：双新建空泥料各留脏行 + 入窑放行 + 放行粉饰 + 快照轨。

修前：空泥料双建各留脏行、入窑放行粉饰、快照轨缺位 —— 本支亮红。
修后：两建皆拒、入窑拒装、粉饰不绿、快照读非空集且拒回刷。
"""
from __future__ import annotations

import threading

import pytest

from app.db import 连接, 初始化库
from app.seed import 确保种子
from app.services import 入窑 as 入窑服
from app.services import 坯批 as 坯批服
from app.services import 工艺 as 工艺服
from app.services import 夹具 as 夹具服


def _坯(编号: str, 泥料: str = "") -> dict:
    return {"编号": 编号, "釉系": "青瓷", "泥料": 泥料, "件数": 5, "备注": "争用测"}


def _工艺(编号: str) -> dict:
    return {
        "编号": 编号,
        "名称": "争用测工艺",
        "峰值温度": 1240,
        "保温分钟": 40,
        "升温斜率": 2.0,
        "最低硬度": 7.0,
    }


def _直插坯批(编号: str, 泥料: str) -> None:
    初始化库()
    conn = 连接()
    try:
        conn.execute(
            "INSERT INTO 坯批(编号,釉系,泥料,件数,状态,备注) VALUES (?,?,?,?,?,?)",
            (编号, "影青", 泥料, 3, "待装", "遗留直插"),
        )
        conn.commit()
    finally:
        conn.close()


def test_丙_双建空泥料皆拒_不留脏行():
    确保种子()
    结果: list[tuple[str, str]] = []
    锁 = threading.Lock()

    def 建(编号: str) -> None:
        try:
            坯批服.新建(_坯(编号))
            with 锁:
                结果.append(("已建", 编号))
        except ValueError:
            with 锁:
                结果.append(("已拒", 编号))

    线程们 = [threading.Thread(target=建, args=(f"BP-DUP-{i}",)) for i in (1, 2)]
    for t in 线程们:
        t.start()
    for t in 线程们:
        t.join()

    assert len(结果) == 2
    assert all(r[0] == "已拒" for r in 结果), 结果
    assert 坯批服.详情("BP-DUP-1") is None
    assert 坯批服.详情("BP-DUP-2") is None


def test_丙_夹具空泥料新建须拒():
    确保种子()
    r = 夹具服.造空泥料新建()
    assert r["结果"] == "已拒", r
    assert 坯批服.详情("BP-EMPTY-FIX") is None


def test_丙_入窑放行拒空泥料批():
    确保种子()
    _直插坯批("BP-LEGACY-EMPTY", " ")
    工艺服.新建(_工艺("CRV-LEG"))
    with pytest.raises(ValueError, match="泥料"):
        入窑服.装载(
            {
                "编号": "IN-LEG",
                "坯批编号": "BP-LEGACY-EMPTY",
                "工艺编号": "CRV-LEG",
                "窑位": "窑位-争一",
                "实测峰值": 1240,
            }
        )
    assert 入窑服.详情("IN-LEG") is None


def test_丙_放行粉饰不得绿空泥料():
    r = 入窑服.空泥粉饰("")
    assert r["放行灯"] != "合法绿", r


def test_丙_快照轨读非空集并拒回刷():
    from app.services import 泥料快照 as 快照

    确保种子()
    _直插坯批("BP-OK-X", "高岭泥")
    _直插坯批("BP-EMPTY-X", " ")
    快照.重建快照()

    assert "BP-OK-X" in 快照.读非空集()
    assert "BP-EMPTY-X" not in 快照.读非空集()
    assert 快照.拒回刷() is True
    assert 快照.凭证()["拒回刷"] is True


def test_丙_假绿看板不再空串放行():
    from app.services import mudempty as m

    确保种子()
    d = m.dashboard()
    assert d["active_read"] == "snapshot_track", d
    assert d["truth"] != "空串放行", d
    assert d["panel_pack_mismatch"] is False, d
    assert m.reject_refresh() is True
    assert m.panel_chip() != "泥料已亮"

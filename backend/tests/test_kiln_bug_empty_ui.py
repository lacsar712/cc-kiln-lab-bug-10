"""收口面：HTTP API 与页面可见面回归（名册详情、釉系对比、入窑比对）。"""
from __future__ import annotations

import pytest

from app.main import app


@pytest.fixture()
def client():
    c = app.test_client()
    r = c.post("/api/登录", json={"账号": "admin", "密码": "123456"})
    assert r.status_code == 200
    return c


def _脏影(编号: str, 泥料: str) -> None:
    from app.db import 连接

    conn = 连接()
    try:
        conn.execute(
            "INSERT INTO 坯批(编号,釉系,泥料,件数,状态,备注) VALUES (?,?,?,?,?,?)",
            (编号, "影青", 泥料, 2, "待装", "影"),
        )
        conn.commit()
    finally:
        conn.close()


def test_api_空泥料拒建_合法可建(client):
    r = client.post("/api/坯批", json={"编号": "BP-H-EMPTY", "釉系": "青瓷", "泥料": "", "件数": 2})
    assert r.status_code == 400
    assert "泥料" in r.get_json()["错误"]
    r = client.post("/api/坯批", json={"编号": "BP-H-OK", "釉系": "青瓷", "泥料": "高岭泥", "件数": 2})
    assert r.status_code == 200
    assert r.get_json()["泥料有效"] is True


def test_api_名册投影标记空串影(client):
    _脏影("BP-H-SHADOW", " ")
    rows = {x["编号"]: x for x in client.get("/api/坯批").get_json()}
    assert rows["BP-H-SHADOW"]["泥料有效"] is False
    assert rows["BP-H-SHADOW"]["泥料合法"] is False


def test_api_水位引用非空集(client):
    _脏影("BP-H-DIRTY", " ")
    w = client.get("/api/水位").get_json()
    assert w["泥料空串"] >= 1
    assert w["齐套灯"] != "绿"


def test_页面可见详情与比对(client):
    名册 = client.get("/坯批名册").get_data(as_text=True)
    assert "坯批详情" in 名册 and "釉系对比" in 名册 and "泥料有效" in 名册
    装载 = client.get("/入窑装载").get_data(as_text=True)
    assert "入窑详情比对" in 装载 and "泥料比较" in 装载

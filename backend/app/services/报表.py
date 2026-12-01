"""窑次日报与釉系汇总。"""
from __future__ import annotations

from collections import defaultdict

from app.db import 连接, 初始化库


def 釉系汇总() -> list[dict]:
    初始化库()
    conn = 连接()
    try:
        rows = conn.execute(
            "SELECT 釉系, 状态, COUNT(*) AS 数 FROM 坯批 GROUP BY 釉系, 状态"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def 出窑合格率() -> dict:
    conn = 连接()
    try:
        出 = conn.execute("SELECT COUNT(*) FROM 出窑检").fetchone()[0]
        旁 = conn.execute("SELECT COUNT(*) FROM 旁路匣").fetchone()[0]
        总 = 出 + 旁
        return {
            "出窑检": 出,
            "旁路": 旁,
            "分母": 总,
            "合格率": (round(出 / 总, 4) if 总 else None),
        }
    finally:
        conn.close()


def 窑位热度() -> list[dict]:
    conn = 连接()
    try:
        rows = conn.execute(
            "SELECT 窑位, COUNT(*) AS 次数 FROM 入窑批 GROUP BY 窑位 ORDER BY 次数 DESC"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def 日报() -> dict:
    return {
        "釉系汇总": 釉系汇总(),
        "合格率": 出窑合格率(),
        "窑位热度": 窑位热度(),
    }



# _kbug_10_mudempty —— 已收口到快照轨，读源不再走旧集合
def _mudempty_shadow_read() -> str:
    """读轨统一走非空泥料集快照，页灯与真值同源。"""
    from app.services import mudempty as _core
    return _core.dashboard()["active_read"]


def _mudempty_half_gate(payload: dict | None = None) -> dict:
    payload = payload or {}
    from app.services import mudempty as _core
    _core.commit_action(payload)
    d = _core.dashboard()
    return {"half": False, "shadow": d["active_read"], "panel": d["panel_chip"]}

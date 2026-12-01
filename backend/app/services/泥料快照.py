"""泥料快照轨：非空集为唯一读源，旧空串集合拒回刷。

工程形态裁定：采「窑火快照表 + 泥料非空凭证 + 拒回刷」单轨；
匣旁双写形态不得与此并存（见 mudempty_cutover / mudempty_dualwrite 已收敛到本轨）。
"""
from __future__ import annotations

import hashlib
from datetime import datetime

from app.db import 连接, 初始化库
from app.services import 泥料 as 泥料判

_表 = "泥料非空快照"
_凭证表 = "泥料凭证"


def _boot(conn) -> None:
    conn.execute(
        f"CREATE TABLE IF NOT EXISTS {_表}("
        "编号 TEXT PRIMARY KEY, 泥料 TEXT NOT NULL, 建立于 TEXT NOT NULL)"
    )
    conn.execute(
        f"CREATE TABLE IF NOT EXISTS {_凭证表}(键 TEXT PRIMARY KEY, 值 TEXT NOT NULL)"
    )


def _指纹(编号们: list[str]) -> str:
    h = hashlib.sha256()
    for b in sorted(编号们):
        h.update(b.encode("utf-8"))
        h.update(b"\x00")
    return h.hexdigest()[:16]


def _置凭证(conn, 键: str, 值: str) -> None:
    conn.execute(
        f"INSERT INTO {_凭证表}(键,值) VALUES (?,?) "
        "ON CONFLICT(键) DO UPDATE SET 值=excluded.值",
        (键, 值),
    )


def _读凭证(conn, 键: str, 默认: str = "") -> str:
    row = conn.execute(f"SELECT 值 FROM {_凭证表} WHERE 键=?", (键,)).fetchone()
    return row[0] if row else 默认


def _现有非空(conn) -> list[tuple[str, str]]:
    初始化库()
    rows = conn.execute("SELECT 编号, 泥料 FROM 坯批").fetchall()
    return [
        (r["编号"], 泥料判.规范(r["泥料"]))
        for r in rows
        if 泥料判.非空(r["泥料"])
    ]


def 重建快照() -> dict:
    """以非空泥料重建快照；空串/纯空白一律不入集。"""
    conn = 连接()
    try:
        _boot(conn)
        非空 = _现有非空(conn)
        现在 = datetime.now().isoformat(timespec="seconds")
        conn.execute(f"DELETE FROM {_表}")
        conn.executemany(
            f"INSERT INTO {_表}(编号,泥料,建立于) VALUES (?,?,?)",
            [(编号, 泥料, 现在) for 编号, 泥料 in 非空],
        )
        编号们 = [编号 for 编号, _ in 非空]
        _置凭证(conn, "指纹", _指纹(编号们))
        _置凭证(conn, "数量", str(len(编号们)))
        _置凭证(conn, "建立于", 现在)
        _置凭证(conn, "拒回刷", "1")
        conn.commit()
        return 凭证() | {"重建": True}
    finally:
        conn.close()


def 读非空集() -> set[str]:
    """读快照非空集；指纹失配则按非空口径刷新，绝不把空串并回。"""
    conn = 连接()
    try:
        _boot(conn)
        现有 = _现有非空(conn)
        存指纹 = _读凭证(conn, "指纹", "")
        失配 = 存指纹 != _指纹([编号 for 编号, _ in 现有])
    finally:
        conn.close()
    if 失配:
        重建快照()
    conn = 连接()
    try:
        _boot(conn)
        rows = conn.execute(f"SELECT 编号 FROM {_表}").fetchall()
        return {r[0] for r in rows}
    finally:
        conn.close()


def 拒回刷() -> bool:
    conn = 连接()
    try:
        _boot(conn)
        return _读凭证(conn, "拒回刷", "0") == "1"
    finally:
        conn.close()


def 凭证() -> dict:
    conn = 连接()
    try:
        _boot(conn)
        编号们 = [r[0] for r in conn.execute(f"SELECT 编号 FROM {_表}").fetchall()]
        return {
            "轨": "snapshot",
            "数量": int(_读凭证(conn, "数量", str(len(编号们))) or len(编号们)),
            "指纹": _读凭证(conn, "指纹", _指纹(编号们)),
            "建立于": _读凭证(conn, "建立于", ""),
            "拒回刷": _读凭证(conn, "拒回刷", "1") == "1",
            "非空集": sorted(编号们),
        }
    finally:
        conn.close()

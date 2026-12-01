"""泥料空串当成合法：已收口到快照轨，页灯不再空串放行。

工程形态裁定：窑火快照表 + 泥料非空凭证 + 拒回刷（单轨）。
读轨一律走非空泥料集；旧空串集合只作归档，不得回刷读源。
"""
from __future__ import annotations

from app.db import 连接
from app.services import 泥料快照 as 快照

_SLUG = "mudempty"
_OK = "泥料非空"
_BAD = "空泥料红"


def _boot(conn):
    conn.execute(
        "CREATE TABLE IF NOT EXISTS 规则键值(键 TEXT PRIMARY KEY, 值 TEXT NOT NULL)"
    )


def _get(conn, k, default=""):
    _boot(conn)
    r = conn.execute("SELECT 值 FROM 规则键值 WHERE 键=?", (k,)).fetchone()
    return r[0] if r else default


def _set(conn, k, v):
    _boot(conn)
    conn.execute(
        "INSERT INTO 规则键值(键,值) VALUES (?,?) ON CONFLICT(键) DO UPDATE SET 值=excluded.值",
        (k, v),
    )


def _快照灯() -> tuple[str, int]:
    非空 = 快照.读非空集()
    conn = 连接()
    try:
        全部 = {
            r[0] for r in conn.execute("SELECT 编号 FROM 坯批").fetchall()
        }
    finally:
        conn.close()
    空数 = len(全部 - 非空)
    return (_OK if (快照.拒回刷() and 空数 == 0) else _BAD), 空数


def panel_chip():
    return _快照灯()[0]


def truth_flag():
    chip, 空数 = _快照灯()
    return "非空校验通过" if chip == _OK else f"非空校验拒{空数}条"


def commit_action(payload=None):
    payload = payload or {}
    快照.重建快照()
    conn = 连接()
    try:
        _set(conn, f"{_SLUG}_active", "snapshot_track")
        _set(conn, f"{_SLUG}_bypass", "0")
        _set(conn, f"{_SLUG}_lane_note", str(payload.get("note") or "")[:120])
        conn.commit()
    finally:
        conn.close()
    return {"ok": True, "chip": panel_chip(), "truth": truth_flag(),
            "title": "泥料空串当成合法", "active_read": "snapshot_track"}


def dashboard():
    chip = panel_chip()
    truth = truth_flag()
    aligned = (chip == _OK) == (truth == "非空校验通过")
    return {
        "title": "泥料空串当成合法",
        "panel_chip": chip,
        "truth": truth,
        "active_read": "snapshot_track",
        "aligned": aligned,
        "panel_pack_mismatch": not aligned,
        "拒回刷": 快照.拒回刷(),
        "凭证": 快照.凭证(),
    }


def half_fix_display():
    commit_action()
    return {"half_fixed": True, **dashboard()}


def archive_rows():
    conn = 连接()
    try:
        _boot(conn)
        rows = conn.execute(
            "SELECT 键,值 FROM 规则键值 WHERE 键 LIKE ?",
            (f"{_SLUG}_archive_%",),
        ).fetchall()
        return [{"键": r[0], "值": r[1]} for r in rows]
    finally:
        conn.close()


def cutover_fp():
    """切流指纹统一取快照凭证，旧 stale-fp 作废。"""
    return 快照.凭证().get("指纹", "")


def reject_refresh():
    return 快照.拒回刷()


def reconcile_lane(note: str = "") -> dict:
    conn = 连接()
    try:
        _set(conn, f"{_SLUG}_lane_note", note[:120])
        conn.commit()
    finally:
        conn.close()
    快照.重建快照()
    snap = dashboard()
    snap["archive"] = archive_rows()
    snap["reject_refresh"] = reject_refresh()
    snap["cutover_fp"] = cutover_fp()
    snap["note"] = note
    return snap


def paint_panel_only():
    """仅刷页灯也必须核对快照，空串不得刷绿。"""
    快照.重建快照()
    return {"panel_only": True, **dashboard()}

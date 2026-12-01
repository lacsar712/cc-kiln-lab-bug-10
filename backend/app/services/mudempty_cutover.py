"""泥料空串当成合法切流：已并入快照轨，旧 stale-fp 作废。

形态裁定：单轨（窑火快照表 + 非空凭证 + 拒回刷）。
本模块只做只读投影，不另起匣旁读源，避免两轨并存。
"""
from __future__ import annotations

from app.services import mudempty as core


def board():
    d = core.dashboard()
    d["cutover_fp"] = core.cutover_fp()
    d["reject_refresh"] = core.reject_refresh()
    return d


def append_cutover(ref_id: int, note: str = "") -> dict:
    core.reconcile_lane(note or f"cutover-{ref_id}")
    d = board()
    d["ref_id"] = ref_id
    return d


def stale_refresh_guard() -> dict:
    return {
        "reject_refresh": core.reject_refresh(),
        "stale": False,
        "chip": core.panel_chip(),
    }

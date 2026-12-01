"""泥料空串当成合法双写：已并入快照轨，不再与快照轨并存。

形态裁定：单轨（窑火快照表 + 非空凭证 + 拒回刷）。
本模块只做只读投影，读源统一走非空泥料集。
"""
from __future__ import annotations

from app.services import mudempty as core
from app.services import 泥料快照 as 快照


def dual_board():
    d = core.dashboard()
    d["dual_chip"] = d["panel_chip"]
    d["archive_count"] = len(快照.凭证().get("非空集", []))
    return d


def apply_dualwrite(note: str = "") -> dict:
    快照.重建快照()
    core.reconcile_lane(note or "dualwrite")
    out = dual_board()
    out["truth"] = core.truth_flag()
    out["archive"] = core.archive_rows()
    return out


def mirror_live_flag(live: str = "") -> dict:
    return {
        "live_flag": live or "",
        "dual_chip": core.panel_chip(),
        "mismatch": core.dashboard()["panel_pack_mismatch"],
    }

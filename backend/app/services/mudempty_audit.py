"""泥料空串当成合法审计汇总。"""
from __future__ import annotations

from app.services import mudempty as core
from app.services import mudempty_cutover as cut
from app.services import mudempty_dualwrite as dual


def audit_summary():
    return {
        "core": core.dashboard(),
        "cutover": cut.board(),
        "dual": dual.dual_board(),
        "half": core.half_fix_display(),
    }

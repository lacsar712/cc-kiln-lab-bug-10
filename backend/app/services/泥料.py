"""泥料非空判定：新建校验与名册投影同源。"""
from __future__ import annotations


def 规范(值: object) -> str:
    """去首尾空白后的泥料文本。"""
    return str(值 if 值 is not None else "").strip()


def 非空(值: object) -> bool:
    """泥料是否非空。空串与纯空白皆视为空。"""
    return bool(规范(值))

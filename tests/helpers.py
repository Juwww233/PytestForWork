"""测试辅助函数：集中构造被测程序的标准返回结果。"""

from typing import Any, Dict, List


def ok_result(
    total: int, start: int, end: int, length: int, subarray: List[int]
) -> Dict[str, Any]:
    """构造可行结果字典，避免测试代码中重复书写六个字段。"""
    return {
        "status": "ok",
        "total": total,
        "start": start,
        "end": end,
        "length": length,
        "subarray": subarray,
    }


def none_result() -> Dict[str, Any]:
    """构造不可行结果字典。"""
    return {
        "status": "none",
        "total": None,
        "start": None,
        "end": None,
        "length": None,
        "subarray": [],
    }

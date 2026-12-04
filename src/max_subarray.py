"""
带长度与禁选约束的最大连续子数组和
=================================

问题描述
--------
给定整数数组 ``nums``、长度范围 ``[min_len, max_len]`` 以及禁选下标集合
``banned``，在所有满足以下条件的连续子数组中，找出元素和最大者：

1. 子数组 ``nums[start:end+1]`` 的长度位于 ``[min_len, max_len]`` 之间；
2. 子数组不能包含任何 ``banned`` 中的下标；
3. 择优顺序为：和最大 → 长度更短 → 起点更小。

禁选下标把原数组切成若干个可用连续段，因此只需在各段内部求解。

接口约定
--------
可行时返回::

    {"status": "ok", "total": int, "start": int, "end": int,
     "length": int, "subarray": list[int]}

无可行子数组时返回::

    {"status": "none", "total": None, "start": None,
     "end": None, "length": None, "subarray": []}

其中 ``subarray`` 是切片副本，修改返回值不会影响入参 ``nums``。
"""

from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


def _validate_inputs(
    nums: Sequence[int],
    min_len: int,
    max_len: int,
    banned: Optional[Iterable[int]],
) -> Tuple[List[int], int, int, set]:
    """校验输入并返回规范化后的 ``(nums, min_len, max_len, banned)``。

    非法输入统一抛出 ``TypeError`` 或 ``ValueError``，便于上层调用者
    区分“参数类型错误”和“参数取值错误”。
    """
    if not isinstance(nums, (list, tuple)):
        raise TypeError("nums 必须是整数数组（list 或 tuple）")
    if any(isinstance(x, bool) or not isinstance(x, int) for x in nums):
        raise TypeError("nums 中的元素必须全部为整数")

    if not isinstance(min_len, int) or isinstance(min_len, bool):
        raise TypeError("min_len 必须是整数")
    if not isinstance(max_len, int) or isinstance(max_len, bool):
        raise TypeError("max_len 必须是整数")
    if min_len < 1:
        raise ValueError("min_len 必须大于等于 1")
    if max_len < min_len:
        raise ValueError("max_len 不能小于 min_len")

    if banned is None:
        banned = ()
    if not isinstance(banned, (list, tuple, set, frozenset)):
        raise TypeError("banned 必须是 list、tuple、set 或 frozenset")

    n = len(nums)
    for index in banned:
        if not isinstance(index, int) or isinstance(index, bool):
            raise TypeError("banned 中的下标必须全部为整数")
        if index < 0 or index >= n:
            raise ValueError(f"禁选下标 {index} 超出数组范围 [0, {n - 1}]")

    return list(nums), min_len, max_len, set(banned)


def _build_segments(
    nums: Sequence[int], banned: set
) -> List[Tuple[int, int]]:
    """用禁选下标把数组切成若干可用连续段。

    返回若干 ``(start, end)`` 闭区间，按起点升序排列；``nums`` 为空或
    全部下标被禁选时返回空列表。
    """
    segments: List[Tuple[int, int]] = []
    current_start = None

    for index in range(len(nums)):
        if index in banned:
            if current_start is not None:
                segments.append((current_start, index - 1))
                current_start = None
        else:
            if current_start is None:
                current_start = index

    if current_start is not None:
        segments.append((current_start, len(nums) - 1))

    return segments


def _best_in_segment(
    nums: Sequence[int],
    seg_start: int,
    seg_end: int,
    min_len: int,
    max_len: int,
) -> Optional[Tuple[int, int, int, int]]:
    """在单个连续段内枚举所有合法子数组，返回该段的最优候选。

    返回 ``(total, start, end, length)``；段长不足 ``min_len`` 时返回
    ``None``。段内使用前缀和，把每个候选的计算量降为 O(1)。
    """
    seg_length = seg_end - seg_start + 1
    if seg_length < min_len:
        return None

    prefix = [0] * (seg_length + 1)
    for offset in range(seg_length):
        prefix[offset + 1] = prefix[offset] + nums[seg_start + offset]

    best = None
    best_key = None
    last_start = seg_end - min_len + 1
    for start in range(seg_start, last_start + 1):
        max_length_here = min(max_len, seg_end - start + 1)
        for length in range(min_len, max_length_here + 1):
            end = start + length - 1
            total = prefix[end - seg_start + 1] - prefix[start - seg_start]
            key = (total, -length, -start)
            if best_key is None or key > best_key:
                best_key = key
                best = (total, start, end, length)

    return best


def _none_result() -> Dict[str, Any]:
    """构造“无可行子数组”的标准返回字典。"""
    return {
        "status": "none",
        "total": None,
        "start": None,
        "end": None,
        "length": None,
        "subarray": [],
    }


def max_subarray_with_bans(
    nums: Sequence[int],
    min_len: int,
    max_len: int,
    banned: Optional[Iterable[int]] = None,
) -> Dict[str, Any]:
    """在长度与禁选约束下求元素和最大的连续子数组。

    :param nums: 整数数组。
    :param min_len: 子数组最小长度，必须大于等于 1。
    :param max_len: 子数组最大长度，必须大于等于 ``min_len``。
    :param banned: 禁选下标集合；``None`` 等价于空集合。
    :return: ``status`` 为 ``"ok"`` 或 ``"none"`` 的结果字典。
    """
    nums, min_len, max_len, banned = _validate_inputs(
        nums, min_len, max_len, banned
    )
    if not nums:
        return _none_result()

    segments = _build_segments(nums, banned)
    best = None
    best_key = None
    for seg_start, seg_end in segments:
        candidate = _best_in_segment(
            nums, seg_start, seg_end, min_len, max_len
        )
        if candidate is None:
            continue
        total, start, end, length = candidate
        key = (total, -length, -start)
        if best_key is None or key > best_key:
            best_key = key
            best = candidate

    if best is None:
        return _none_result()

    total, start, end, length = best
    return {
        "status": "ok",
        "total": total,
        "start": start,
        "end": end,
        "length": length,
        "subarray": list(nums[start:end + 1]),
    }

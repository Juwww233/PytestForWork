"""pytest 共享 Fixture。

``call`` 把“补齐 max_len + 调用被测函数”的重复逻辑集中起来；
``typical_array`` 提供一组贯穿多个测试类的典型输入。
"""

import pytest

from max_subarray import max_subarray_with_bans


@pytest.fixture
def call():
    """返回一个简化调用的函数，未指定 max_len 时默认取数组长度。"""

    def _call(nums, min_len=1, max_len=None, banned=None):
        if max_len is None:
            max_len = max(len(nums), 1)
        return max_subarray_with_bans(nums, min_len, max_len, banned)

    return _call


@pytest.fixture
def typical_array():
    """典型混合数组，最大子数组为 [3, 4, -1, 5]。"""
    return [1, -2, 3, 4, -1, 5]

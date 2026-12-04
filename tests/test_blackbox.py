"""黑盒测试。

按照“等价类划分 → 边界值分析 → 决策表 → 场景法”的顺序组织用例，
只依据题目描述设计输入与预期输出，不依赖被测代码的内部实现。
"""

import pytest

from helpers import none_result, ok_result
from max_subarray import max_subarray_with_bans

pytestmark = pytest.mark.blackbox


class TestEquivalencePartitioning:
    """等价类划分：有效等价类验证功能，无效等价类验证异常处理。"""

    @pytest.mark.parametrize(
        ("nums", "min_len", "max_len", "banned", "expected"),
        [
            pytest.param(
                [1, -2, 3, 4, -1, 5],
                1,
                6,
                [],
                ok_result(11, 2, 5, 4, [3, 4, -1, 5]),
                id="EP-01 普通混合数组",
            ),
            pytest.param(
                [7], 1, 1, [], ok_result(7, 0, 0, 1, [7]),
                id="EP-02 单元素数组",
            ),
            pytest.param(
                [-3, -1, -5],
                1,
                3,
                [],
                ok_result(-1, 1, 1, 1, [-1]),
                id="EP-03 全负数组",
            ),
            pytest.param(
                [0, 0, 5, 0],
                1,
                4,
                [],
                ok_result(5, 2, 2, 1, [5]),
                id="EP-04 含零数组",
            ),
            pytest.param(
                [1, 10, 3, 4],
                1,
                4,
                [1],
                ok_result(7, 2, 3, 2, [3, 4]),
                id="EP-05 禁选切分数组",
            ),
            pytest.param(
                [1, 2, 3],
                1,
                3,
                None,
                ok_result(6, 0, 2, 3, [1, 2, 3]),
                id="EP-06 banned为None",
            ),
            pytest.param([], 1, 1, [], none_result(), id="EP-07 空数组"),
            pytest.param(
                [1, 2], 3, 4, [], none_result(),
                id="EP-08 最小长度超过数组长度",
            ),
            pytest.param(
                [1, 2, 3],
                1,
                3,
                [0, 1, 2],
                none_result(),
                id="EP-09 全部下标禁选",
            ),
            pytest.param(
                [-5, -2, -8],
                1,
                3,
                [1],
                ok_result(-5, 0, 0, 1, [-5]),
                id="EP-10 全负且含禁选",
            ),
            pytest.param(
                [10**9, -(10**9), 10**9],
                1,
                2,
                [],
                ok_result(10**9, 0, 0, 1, [10**9]),
                id="EP-11 大整数运算",
            ),
            pytest.param(
                [5, -100, 4, 6, -100, 7],
                1,
                2,
                [1, 4],
                ok_result(10, 2, 3, 2, [4, 6]),
                id="EP-12 多段择优",
            ),
        ],
    )
    def test_valid_equivalence_classes(
        self, call, nums, min_len, max_len, banned, expected
    ):
        """有效等价类：输入应落入正常处理流程并返回预期结果。"""
        assert call(nums, min_len, max_len, banned) == expected

    @pytest.mark.parametrize(
        ("nums", "min_len", "max_len", "banned", "exc_type", "match"),
        [
            pytest.param(
                "123", 1, 3, [], TypeError, "nums",
                id="EP-13 nums为字符串",
            ),
            pytest.param(
                [1, 2.5], 1, 2, [], TypeError, "整数",
                id="EP-14 nums含浮点数",
            ),
            pytest.param(
                [1, True], 1, 2, [], TypeError, "整数",
                id="EP-15 nums含布尔值",
            ),
            pytest.param(
                [1], 0, 1, [], ValueError, "min_len",
                id="EP-16 min_len为0",
            ),
            pytest.param(
                [1], -1, 1, [], ValueError, "min_len",
                id="EP-17 min_len为负数",
            ),
            pytest.param(
                [1, 2], 2, 1, [], ValueError, "max_len",
                id="EP-18 max_len小于min_len",
            ),
            pytest.param(
                [1, 2, 3], 1, 3, [3], ValueError, "禁选下标",
                id="EP-19 禁选下标越界",
            ),
            pytest.param(
                [1, 2, 3], 1, 3, [-1], ValueError, "禁选下标",
                id="EP-20 禁选下标为负",
            ),
            pytest.param(
                [1, 2], 1, 2, [0.5], TypeError, "整数",
                id="EP-21 禁选下标含浮点",
            ),
            pytest.param(
                [1], 1, 1, "0", TypeError, "banned",
                id="EP-22 banned为字符串",
            ),
            pytest.param(
                [1], True, 1, [], TypeError, "min_len",
                id="EP-23 min_len为布尔值",
            ),
            pytest.param(
                [1], 1, 2.0, [], TypeError, "max_len",
                id="EP-24 max_len为浮点数",
            ),
            pytest.param(
                None, 1, 1, [], TypeError, "nums",
                id="EP-25 nums为None",
            ),
        ],
    )
    def test_invalid_equivalence_classes(
        self, nums, min_len, max_len, banned, exc_type, match
    ):
        """无效等价类：程序应拒绝输入并给出可读的错误信息。"""
        with pytest.raises(exc_type, match=match):
            max_subarray_with_bans(nums, min_len, max_len, banned)


class TestBoundaryValueAnalysis:
    """边界值分析：长度、下标和禁选位置的上下边界。"""

    @pytest.mark.parametrize(
        ("nums", "min_len", "max_len", "banned", "expected"),
        [
            pytest.param(
                [5, -2, 7], 1, 1, [], ok_result(7, 2, 2, 1, [7]),
                id="BV-01 长度下界min=max=1",
            ),
            pytest.param(
                [1, -2, 3, 4],
                4,
                4,
                [],
                ok_result(6, 0, 3, 4, [1, -2, 3, 4]),
                id="BV-02 长度上界min=max=n",
            ),
            pytest.param(
                [1, 2, 3, 4],
                2,
                2,
                [],
                ok_result(7, 2, 3, 2, [3, 4]),
                id="BV-03 min=max=2",
            ),
            pytest.param(
                [1, 2, 3], 1, 10, [], ok_result(6, 0, 2, 3, [1, 2, 3]),
                id="BV-04 max_len超过数组长度",
            ),
            pytest.param(
                [1, 2, 3], 1, 3, [0], ok_result(5, 1, 2, 2, [2, 3]),
                id="BV-05 禁选首下标",
            ),
            pytest.param(
                [1, 2, 3], 1, 3, [2], ok_result(3, 0, 1, 2, [1, 2]),
                id="BV-06 禁选尾下标",
            ),
            pytest.param(
                [1, 2, 3, 4],
                1,
                4,
                [1, 2],
                ok_result(4, 3, 3, 1, [4]),
                id="BV-07 相邻禁选",
            ),
            pytest.param(
                [1, 2, 3], 2, 3, [1], none_result(),
                id="BV-08 禁选后段长不足",
            ),
            pytest.param(
                [1, 2, 9], 1, 2, [1], ok_result(9, 2, 2, 1, [9]),
                id="BV-09 min_len等于可用段长",
            ),
            pytest.param(
                [1, 2, 3], 2, 3, [0], ok_result(5, 1, 2, 2, [2, 3]),
                id="BV-10 max_len等于可用段长",
            ),
            pytest.param(
                [9, 8, 7],
                1,
                3,
                [0, 2],
                ok_result(8, 1, 1, 1, [8]),
                id="BV-11 禁选后仅剩单元素",
            ),
            pytest.param(
                [1, 2], 1, 2, [], ok_result(3, 0, 1, 2, [1, 2]),
                id="BV-12 空禁选集合",
            ),
        ],
    )
    def test_length_and_index_boundaries(
        self, call, nums, min_len, max_len, banned, expected
    ):
        """长度和禁选下标的边界组合应返回准确结果。"""
        assert call(nums, min_len, max_len, banned) == expected


class TestDecisionTable:
    """决策表法：验证“和最大 → 长度更短 → 起点更小”的择优规则。"""

    @pytest.mark.parametrize(
        ("nums", "min_len", "max_len", "banned", "expected"),
        [
            pytest.param(
                [10, -1, -1, -1],
                1,
                4,
                [],
                ok_result(10, 0, 0, 1, [10]),
                id="DT-01 和更大优先于长度更短",
            ),
            pytest.param(
                [2, -1, -1, 2],
                1,
                4,
                [],
                ok_result(2, 0, 0, 1, [2]),
                id="DT-02 同和时长度更短优先",
            ),
            pytest.param(
                [1, 2, -5, 1, 2],
                1,
                5,
                [],
                ok_result(3, 0, 1, 2, [1, 2]),
                id="DT-03 同和同长时起点更小优先",
            ),
            pytest.param(
                [-2, -2], 1, 2, [], ok_result(-2, 0, 0, 1, [-2]),
                id="DT-04 全负数同和取短",
            ),
        ],
    )
    def test_selection_rules(
        self, call, nums, min_len, max_len, banned, expected
    ):
        """按决策表逐条验证择优动作。"""
        assert call(nums, min_len, max_len, banned) == expected


class TestScenario:
    """场景法：覆盖禁选分段、全负、不可行等典型业务场景。"""

    @pytest.mark.smoke
    def test_banned_splits_array_and_middle_segment_wins(self, call):
        """禁选把数组切成三段，最优子数组位于中间段。"""
        result = call([5, -100, 4, 6, -100, 7], 1, 2, [1, 4])
        assert result == ok_result(10, 2, 3, 2, [4, 6])

    def test_banned_cuts_off_single_peak(self, call):
        """禁选下标切掉峰值后，只能在剩余段内取最优。"""
        result = call([1, 2, 3], 1, 3, [2])
        assert result == ok_result(3, 0, 1, 2, [1, 2])

    def test_all_negative_with_banned_index(self, call):
        """全负数场景仍须返回合法的负数最大值。"""
        result = call([-1, -2, -3], 1, 2, [1])
        assert result == ok_result(-1, 0, 0, 1, [-1])

    def test_no_feasible_subarray(self, call):
        """唯一元素被禁选时无可行子数组。"""
        assert call([1], 1, 1, [0]) == none_result()

    def test_banned_leaves_one_segment(self, call):
        """禁选后只剩一个长度为 2 的段。"""
        result = call([1, 2, 3, 4], 2, 3, [1])
        assert result == ok_result(7, 2, 3, 2, [3, 4])

    def test_same_sum_in_two_segments_prefers_shorter(self, call):
        """多个段出现同和时，长度更短的候选获胜。"""
        result = call([2, -9, 1, 1], 1, 2, [1])
        assert result == ok_result(2, 0, 0, 1, [2])


class TestOutputContract:
    """输出契约：字段完整性、类型以及切片副本语义。"""

    def test_ok_result_has_exact_keys_and_types(self, call):
        """可行结果应包含且仅包含约定的六个字段。"""
        result = call([1, 2, 3], 1, 3, [])
        assert set(result) == {
            "status", "total", "start", "end", "length", "subarray"
        }
        assert result["status"] == "ok"
        assert isinstance(result["total"], int)
        assert isinstance(result["start"], int)
        assert isinstance(result["end"], int)
        assert isinstance(result["length"], int)
        assert isinstance(result["subarray"], list)

    def test_none_result_has_exact_keys_and_null_values(self, call):
        """不可行结果的五个业务字段应全部为 None，subarray 为空列表。"""
        result = call([1], 1, 1, [0])
        assert result == none_result()
        assert set(result) == {
            "status", "total", "start", "end", "length", "subarray"
        }

    def test_subarray_is_a_copy(self, call):
        """返回的 subarray 是切片副本，修改它不应影响原数组。"""
        nums = [1, 2, 3]
        result = call(nums, 1, 3, [])
        result["subarray"].append(999)
        assert nums == [1, 2, 3]

    def test_input_array_is_not_mutated(self, call):
        """被测函数不应修改调用方传入的数组。"""
        nums = [3, -1, 2]
        original = list(nums)
        call(nums, 1, 3, [])
        assert nums == original

    def test_tuple_input_returns_list_subarray(self):
        """tuple 输入同样合法，subarray 仍返回 list 切片副本。"""
        result = max_subarray_with_bans((1, 2, 3), 1, 3, None)
        assert result["subarray"] == [1, 2, 3]
        assert isinstance(result["subarray"], list)

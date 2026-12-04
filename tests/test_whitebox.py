"""白盒测试。

依据被测代码的控制流设计用例，覆盖语句、判定、条件、基本路径和
循环边界，并用独立的暴力实现作为测试预言（oracle）交叉验证。
"""

import random

import pytest

from helpers import none_result, ok_result
from max_subarray import (
    _best_in_segment,
    _build_segments,
    _none_result,
    _validate_inputs,
    max_subarray_with_bans,
)

pytestmark = pytest.mark.whitebox


class TestValidateInputs:
    """针对输入校验函数的判定与条件覆盖。"""

    def test_valid_input_is_normalized(self):
        """合法输入返回 (数组副本, min_len, max_len, banned 集合)。"""
        nums, min_len, max_len, banned = _validate_inputs(
            (1, 2, 3), 2, 3, [1, 1]
        )
        assert nums == [1, 2, 3]
        assert isinstance(nums, list)
        assert (min_len, max_len, banned) == (2, 3, {1})

    def test_none_banned_is_normalized_to_empty_set(self):
        """banned=None 应规范化为空集合。"""
        assert _validate_inputs([1], 1, 1, None)[3] == set()

    def test_frozenset_banned_is_accepted(self):
        """frozenset 也是合法的禁选集合。"""
        assert _validate_inputs([1], 1, 1, frozenset({0}))[3] == {0}

    @pytest.mark.parametrize(
        ("nums", "min_len", "max_len", "banned", "exc_type"),
        [
            pytest.param(123, 1, 1, [], TypeError, id="C-01 nums非容器"),
            pytest.param([1.0], 1, 1, [], TypeError, id="C-02 元素浮点"),
            pytest.param([False], 1, 1, [], TypeError, id="C-03 元素布尔"),
            pytest.param([1], "1", 1, [], TypeError, id="C-04 min_len字符串"),
            pytest.param([1], True, 1, [], TypeError, id="C-05 min_len布尔"),
            pytest.param([1], 1, 1.0, [], TypeError, id="C-06 max_len浮点"),
            pytest.param([1], 1, False, [], TypeError, id="C-07 max_len布尔"),
            pytest.param([1], 0, 1, [], ValueError, id="C-08 min_len为0"),
            pytest.param([1], 1, 0, [], ValueError, id="C-09 max_len过小"),
            pytest.param([1], 1, 1, 5, TypeError, id="C-10 banned非容器"),
            pytest.param([1], 1, 1, [True], TypeError, id="C-11 下标布尔"),
            pytest.param([1], 1, 1, [-1], ValueError, id="C-12 下标为负"),
            pytest.param([1], 1, 1, [1], ValueError, id="C-13 下标越界"),
        ],
    )
    def test_invalid_atomic_conditions(
        self, nums, min_len, max_len, banned, exc_type
    ):
        """每个原子条件都取到真、假两种结果。"""
        with pytest.raises(exc_type):
            _validate_inputs(nums, min_len, max_len, banned)

    def test_valid_atomic_conditions(self):
        """所有原子条件为假的合法路径。"""
        assert _validate_inputs([1], 1, 1, [0])[3] == {0}


class TestBuildSegments:
    """针对禁选分段函数的循环与判定覆盖。"""

    @pytest.mark.parametrize(
        ("nums", "banned", "expected"),
        [
            pytest.param([], set(), [], id="S-01 空数组循环0次"),
            pytest.param([1], set(), [(0, 0)], id="S-02 单元素无禁选"),
            pytest.param(
                [1, 2, 3], set(), [(0, 2)], id="S-03 多元素无禁选"
            ),
            pytest.param([1, 2, 3], {0}, [(1, 2)], id="S-04 首下标禁选"),
            pytest.param([1, 2, 3], {2}, [(0, 1)], id="S-05 尾下标禁选"),
            pytest.param(
                [1, 2, 3], {1}, [(0, 0), (2, 2)], id="S-06 中间禁选"
            ),
            pytest.param(
                [1, 2, 3, 4], {1, 2}, [(0, 0), (3, 3)],
                id="S-07 相邻禁选",
            ),
            pytest.param(
                [1, 2, 3], {0, 1, 2}, [], id="S-08 全部禁选"
            ),
            pytest.param(
                [1, 2, 3, 4, 5], {0, 4}, [(1, 3)],
                id="S-09 集合无序",
            ),
        ],
    )
    def test_segment_patterns(self, nums, banned, expected):
        """不同禁选位置应切出正确的连续段。"""
        assert _build_segments(nums, banned) == expected


class TestBestInSegment:
    """针对段内枚举函数的循环边界与择优条件覆盖。"""

    def test_short_segment_returns_none(self):
        """段长小于 min_len 时直接返回 None（判定为真）。"""
        assert _best_in_segment([1], 0, 0, 2, 2) is None

    def test_exact_min_length_has_single_candidate(self):
        """外层循环只执行一次、内层循环只执行一次。"""
        assert _best_in_segment([5], 0, 0, 1, 1) == (5, 0, 0, 1)

    def test_larger_sum_wins(self):
        """和更大的候选替换当前最优（key > best_key 为真）。"""
        assert _best_in_segment([1, 9], 0, 1, 1, 1) == (9, 1, 1, 1)

    def test_shorter_length_wins_on_tie(self):
        """同和时长度更短的候选获胜。"""
        assert _best_in_segment([2, -1, -1, 2], 0, 3, 1, 4) == (
            2, 0, 0, 1
        )

    def test_smaller_start_wins_on_tie(self):
        """同和同长时起点更小的候选获胜。"""
        assert _best_in_segment([1, 2, -5, 1, 2], 0, 4, 1, 5) == (
            3, 0, 1, 2
        )

    def test_max_len_caps_candidate_length(self):
        """max_len 小于段长时，只枚举允许的长度。"""
        assert _best_in_segment([1, 2, 3], 0, 2, 1, 1) == (3, 2, 2, 1)

    def test_prefix_sum_matches_direct_sum(self):
        """前缀和计算结果与直接求和一致。"""
        nums = [1, 2, 3, 4]
        total, start, end, length = _best_in_segment(nums, 0, 3, 2, 3)
        assert total == sum(nums[start:end + 1])
        assert length == end - start + 1


class TestMainPaths:
    """主函数基本路径覆盖。"""

    @pytest.mark.parametrize(
        ("nums", "min_len", "max_len", "banned", "expected"),
        [
            pytest.param([], 1, 1, [], none_result(), id="P-01 空数组"),
            pytest.param(
                [1, 2], 1, 2, [0, 1], none_result(),
                id="P-02 全部禁选-循环0次",
            ),
            pytest.param(
                [1, 2], 2, 2, [0], none_result(),
                id="P-03 段长不足-循环1次",
            ),
            pytest.param(
                [1, 2, 3], 1, 3, [], ok_result(6, 0, 2, 3, [1, 2, 3]),
                id="P-04 单段可行-首个候选",
            ),
            pytest.param(
                [1, -9, 5, -9, 3], 1, 1, [1, 3],
                ok_result(5, 2, 2, 1, [5]),
                id="P-05 后段更优-替换",
            ),
            pytest.param(
                [5, -9, 1, -9, 3], 1, 1, [1, 3],
                ok_result(5, 0, 0, 1, [5]),
                id="P-06 后段更差-保持",
            ),
        ],
    )
    def test_basis_paths(
        self, call, nums, min_len, max_len, banned, expected
    ):
        """六条基本路径分别覆盖空输入、循环零次、段不足、单段、
        后段替换与后段保持。"""
        assert call(nums, min_len, max_len, banned) == expected

    def test_validation_exception_path(self):
        """参数校验失败走异常路径。"""
        with pytest.raises(ValueError):
            max_subarray_with_bans([1], 0, 1, [])

    def test_banned_none_path(self):
        """banned=None 走规范化路径。"""
        assert max_subarray_with_bans([1], 1, 1, None) == ok_result(
            1, 0, 0, 1, [1]
        )


class TestLoopBoundaries:
    """循环测试：零次、一次、多次以及内层循环的上下界。"""

    def test_build_segments_zero_one_many(self):
        """分段循环分别执行 0、1、多次。"""
        assert _build_segments([], set()) == []
        assert _build_segments([1], set()) == [(0, 0)]
        assert _build_segments([1, 1, 1], set()) == [(0, 2)]

    def test_best_in_segment_outer_loop_one_and_many(self):
        """外层 start 循环一次与多次。"""
        one_start = _best_in_segment([1, 2], 0, 1, 2, 2)
        many_starts = _best_in_segment([1, 2, 3], 0, 2, 1, 3)
        assert one_start == (3, 0, 1, 2)
        assert many_starts == (6, 0, 2, 3)

    def test_best_in_segment_inner_loop_one_and_many(self):
        """内层 length 循环一次与多次。"""
        one_length = _best_in_segment([1, 9, 2], 0, 2, 2, 2)
        many_lengths = _best_in_segment([1, 9, 2], 0, 2, 1, 3)
        assert one_length == (11, 1, 2, 2)
        assert many_lengths == (12, 0, 2, 3)

    def test_main_segment_loop_zero_one_many(self, call):
        """主函数对段的循环分别执行 0、1、多次。"""
        assert call([1], 1, 1, [0]) == none_result()
        assert call([1, 2], 1, 2, [1]) == ok_result(1, 0, 0, 1, [1])
        result = call([1, -9, 2, -9, 3], 1, 1, [1, 3])
        assert result == ok_result(3, 4, 4, 1, [3])

    def test_banned_validation_loop_zero_one_many(self):
        """禁选校验循环分别执行 0、1、多次。"""
        assert _validate_inputs([1], 1, 1, None)[3] == set()
        assert _validate_inputs([1, 2], 1, 2, [0])[3] == {0}
        assert _validate_inputs([1, 2, 3], 1, 3, [0, 2])[3] == {0, 2}


class TestConditionCoverage:
    """条件覆盖：让复合条件中的每个原子条件都取到真和假。"""

    @pytest.mark.parametrize(
        ("nums", "min_len", "max_len", "banned", "should_raise"),
        [
            pytest.param([1], 1, 1, [], False, id="CC-01 全部为假"),
            pytest.param(0, 1, 1, [], True, id="CC-02 nums类型为真"),
            pytest.param([1.0], 1, 1, [], True, id="CC-03 元素类型为真"),
            pytest.param([1], 0, 1, [], True, id="CC-04 min_len<1为真"),
            pytest.param([1], 1, 0, [], True, id="CC-05 max_len<min为真"),
            pytest.param([1], 1, 1, 0, True, id="CC-06 banned类型为真"),
            pytest.param([1], 1, 1, [-1], True, id="CC-07 下标<0为真"),
            pytest.param([1], 1, 1, [1], True, id="CC-08 下标>=n为真"),
        ],
    )
    def test_atomic_condition_outcomes(
        self, nums, min_len, max_len, banned, should_raise
    ):
        """按原子条件真值组合执行，覆盖条件覆盖要求。"""
        if should_raise:
            with pytest.raises((TypeError, ValueError)):
                max_subarray_with_bans(nums, min_len, max_len, banned)
        else:
            assert max_subarray_with_bans(
                nums, min_len, max_len, banned
            )["status"] == "ok"

    def test_best_key_condition_outcomes(self):
        """best_key 为 None、key 更大、key 更小三种分支。"""
        # best_key is None：首个候选
        assert _best_in_segment([1], 0, 0, 1, 1) == (1, 0, 0, 1)
        # key > best_key：后续更优候选
        assert _best_in_segment([1, 2], 0, 1, 1, 1) == (2, 1, 1, 1)
        # 两个条件均为假：后续更差候选
        assert _best_in_segment([2, 1], 0, 1, 1, 1) == (2, 0, 0, 1)


class TestReferenceOracle:
    """用独立的暴力实现作为测试预言，交叉验证大量随机输入。"""

    @staticmethod
    def _brute_force(nums, min_len, max_len, banned):
        best_key = None
        best = None
        for start in range(len(nums)):
            for end in range(start, len(nums)):
                length = end - start + 1
                if length < min_len or length > max_len:
                    continue
                if any(i in banned for i in range(start, end + 1)):
                    continue
                total = sum(nums[start:end + 1])
                key = (total, -length, -start)
                if best_key is None or key > best_key:
                    best_key = key
                    best = (total, start, end, length)
        if best is None:
            return none_result()
        total, start, end, length = best
        return ok_result(
            total, start, end, length, list(nums[start:end + 1])
        )

    @pytest.mark.regression
    def test_random_cases_match_brute_force(self):
        """200 组确定性随机输入与暴力实现结果完全一致。"""
        rng = random.Random(20261204)
        for _ in range(200):
            n = rng.randint(0, 8)
            nums = [rng.randint(-9, 9) for _ in range(n)]
            min_len = rng.randint(1, max(n, 1))
            max_len = rng.randint(min_len, max(min_len, n))
            banned = {i for i in range(n) if rng.random() < 0.25}
            actual = max_subarray_with_bans(
                nums, min_len, max_len, banned
            )
            expected = self._brute_force(nums, min_len, max_len, banned)
            assert actual == expected, (
                f"nums={nums}, min_len={min_len}, "
                f"max_len={max_len}, banned={banned}"
            )

    @pytest.mark.parametrize(
        ("nums", "min_len", "max_len", "banned"),
        [
            ([3, -1, 2], 1, 3, []),
            ([1, -2, 3, 4], 2, 3, [1]),
            ([-4, -2, -7], 1, 3, [1]),
            ([5], 1, 1, []),
            ([], 1, 1, []),
        ],
    )
    def test_selected_cases_match_brute_force(
        self, nums, min_len, max_len, banned
    ):
        """典型手算用例同样与暴力实现一致。"""
        assert max_subarray_with_bans(
            nums, min_len, max_len, banned
        ) == self._brute_force(nums, min_len, max_len, banned)


class TestResultContract:
    """结果字典的契约测试。"""

    def test_none_result_contract(self):
        """不可行结果字段完整且取值符合约定。"""
        result = _none_result()
        assert result == {
            "status": "none",
            "total": None,
            "start": None,
            "end": None,
            "length": None,
            "subarray": [],
        }

    def test_ok_result_is_built_from_slice_copy(self):
        """可行结果的 subarray 应为切片副本。"""
        nums = [1, 2, 3]
        result = max_subarray_with_bans(nums, 1, 3, [])
        assert result["subarray"] == nums
        assert result["subarray"] is not nums

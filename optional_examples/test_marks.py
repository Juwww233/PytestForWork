"""skip、skipif、xfail 与 filterwarnings 演示。"""

import sys
import warnings

import pytest


@pytest.mark.skip(reason="演示 skip：无条件跳过")
def test_skip():
    """无条件跳过，不会执行函数体。"""
    assert False


@pytest.mark.skipif(sys.platform == "darwin", reason="演示 skipif：macOS 上跳过")
def test_skipif():
    """在 macOS 上跳过，在其它平台执行。"""
    assert True


@pytest.mark.xfail(reason="演示 xfail：预期失败", strict=True)
def test_xfail():
    """预期失败；如果意外通过，strict=True 会把它判为失败。"""
    assert False


@pytest.mark.filterwarnings("error::DeprecationWarning")
def test_filterwarnings():
    """把弃用警告转换成异常，再用 pytest.raises 捕获。"""
    with pytest.raises(DeprecationWarning):
        warnings.warn("演示弃用警告", DeprecationWarning)

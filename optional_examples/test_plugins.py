"""pytest-mock 与 pytest-rerunfailures 插件演示。"""

import pytest


def add(a, b):
    """被监视、被替换的简单函数。"""
    return a + b


def test_mocker_spy(mocker):
    """mocker.spy 记录调用，同时保留原函数的真实行为。"""
    spy = mocker.spy(__import__(__name__), "add")
    assert add(2, 3) == 5
    spy.assert_called_once_with(2, 3)


def test_mocker_patch(mocker):
    """mocker.patch 临时替换函数，测试结束后自动恢复。"""
    fake = mocker.patch(__name__ + ".add", return_value=99)
    assert add(1, 1) == 99
    fake.assert_called_once_with(1, 1)


attempts = {"count": 0}


@pytest.mark.flaky(reruns=2, reruns_delay=0)
def test_rerun_until_pass():
    """第一次失败，pytest-rerunfailures 重跑后第二次通过。"""
    attempts["count"] += 1
    if attempts["count"] < 2:
        assert False, "第一次故意失败，等待插件重跑"
    assert attempts["count"] == 2

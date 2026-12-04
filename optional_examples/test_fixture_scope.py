"""Fixture 作用域、依赖、yield 清理与 usefixtures 演示。"""

import pytest


def test_function_scope_is_independent(function_resource):
    """两个测试各自拿到新的 function 级 Fixture。"""
    assert function_resource["used"] == 0
    function_resource["used"] += 1
    assert function_resource["used"] == 1


def test_function_scope_is_independent_again(function_resource):
    """上一个测试的修改不会泄漏到当前测试。"""
    assert function_resource["used"] == 0


def test_module_scope_is_shared(module_resource):
    """module 级 Fixture 在同一个文件内共享。"""
    module_resource["used"] += 1
    assert module_resource["used"] >= 1


def test_module_scope_is_shared_again(module_resource):
    """同一文件内再次使用时，状态继续累加。"""
    module_resource["used"] += 1
    assert module_resource["used"] >= 2


def test_yield_cleanup(managed_resource):
    """yield 之前完成准备，测试结束后自动清理。"""
    assert managed_resource["path"].exists()
    assert managed_resource["closed"] is False


@pytest.mark.usefixtures("module_resource")
def test_usefixtures_runs_without_return_value():
    """usefixtures 只需要 Fixture 的副作用，不需要返回值。"""
    assert True


def test_fixture_dependency(dependent_resource):
    """dependent_resource 依赖 function_resource。"""
    assert dependent_resource["dependent"] is True

"""optional_examples 专用 Fixture，演示作用域、依赖与 yield 清理。"""

import pytest


@pytest.fixture
def function_resource():
    """默认 function 作用域：每个测试函数获得独立实例。"""
    return {"name": "function", "used": 0}


@pytest.fixture(scope="module")
def module_resource():
    """module 作用域：同一个测试文件内的测试共享一个实例。"""
    return {"name": "module", "used": 0}


@pytest.fixture
def managed_resource(tmp_path):
    """yield 之前的代码负责准备，yield 之后的代码负责清理。"""
    path = tmp_path / "demo.txt"
    path.write_text("demo", encoding="utf-8")
    resource = {"path": path, "closed": False}
    yield resource
    resource["closed"] = True
    path.unlink(missing_ok=True)


@pytest.fixture
def dependent_resource(function_resource):
    """Fixture 依赖：先执行 function_resource，再补充数据。"""
    function_resource["dependent"] = True
    return function_resource


def pytest_collection_modifyitems(config, items):
    """演示 pytest 收集钩子：把带 smoke 标记的用例排在最前面。"""
    items.sort(key=lambda item: 0 if item.get_closest_marker("smoke") else 1)

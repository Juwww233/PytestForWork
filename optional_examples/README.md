# optional_examples 说明

本目录用于演示 pytest 的进阶特性，**不参与正式 115 条用例统计**。
根目录 `pytest.ini` 的 `testpaths = tests`，所以直接执行 `pytest` 不会收集本目录；
需要时显式指定文件路径。

## 1. Fixture 作用域、依赖、yield 清理、usefixtures

```bash
pytest optional_examples/test_fixture_scope.py -v
```

演示内容：

- `scope="function"` 与 `scope="module"` 的区别；
- `yield` 之前准备、之后清理；
- Fixture 依赖另一个 Fixture；
- `@pytest.mark.usefixtures` 只执行副作用、不取返回值。
- `conftest.py` 中的 `pytest_collection_modifyitems` 钩子：收集阶段调整用例顺序。

## 2. skip、skipif、xfail、filterwarnings

```bash
pytest optional_examples/test_marks.py -v
```

演示内容：

- `@pytest.mark.skip`：无条件跳过；
- `@pytest.mark.skipif`：按条件跳过；
- `@pytest.mark.xfail`：预期失败，`strict=True` 时意外通过也算失败；
- `@pytest.mark.filterwarnings`：把指定警告转成异常。

## 3. 插件

```bash
# pytest-mock：mocker.spy / mocker.patch
pytest optional_examples/test_plugins.py -v -k "mock"

# pytest-rerunfailures：失败重跑
pytest optional_examples/test_plugins.py -v -k "rerun"

# pytest-xdist：两个进程并行
pytest optional_examples -n 2

# pytest-html：生成 HTML 报告
pytest optional_examples --html=optional_examples/report.html --self-contained-html

# JUnit XML：pytest 自带，不需要插件
pytest optional_examples --junitxml=optional_examples/report.xml
```

## 4. 插件安装

```bash
pip install pytest-cov pytest-html pytest-xdist pytest-rerunfailures pytest-mock
```

说明：

- `pytest-cov` 用于统计语句与分支覆盖率；
- `pytest-html` 生成可视化 HTML 报告；
- `pytest-xdist` 用多个进程并行执行；
- `pytest-rerunfailures` 对不稳定用例自动重跑；
- `pytest-mock` 提供 `mocker` Fixture，用于 spy、patch 和断言调用；
- JUnit XML 由 pytest 内置支持，不需要额外插件。

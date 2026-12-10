# 基于 pytest 的自动化单元测试实践

被测问题：**带长度与禁选约束的最大连续子数组和**。

## 实践报告

- `基于pytest的自动化单元测试实践_报告.docx`
- `基于pytest的自动化单元测试实践_报告.pdf`

报告共 28 页，包含目录、问题描述、被测代码、黑盒/白盒测试用例表、pytest 实现、
执行结果、覆盖率统计和 500 字左右的测试用例设计体会；完整源代码与测试代码见项目仓库。

## 1. 项目结构

```text
pytest_subarray_practice/
├── pytest.ini                 # pytest 配置：测试目录、标记、导入路径
├── requirements.txt           # 依赖清单
├── src/
│   └── max_subarray.py        # 被测程序（194 行，含输入校验、分段、前缀和）
├── tests/
│   ├── conftest.py            # 共享 Fixture
│   ├── helpers.py             # 标准结果字典构造函数
│   ├── test_blackbox.py       # 黑盒测试：等价类、边界值、决策表、场景法
│   └── test_whitebox.py       # 白盒测试：语句、判定、条件、路径、循环、测试预言
├── optional_examples/         # 进阶特性演示：作用域、yield、skip/xfail、插件
│   ├── conftest.py            # 演示用 Fixture
│   ├── test_fixture_scope.py  # Fixture 作用域、依赖、yield、usefixtures
│   ├── test_marks.py          # skip、skipif、xfail、filterwarnings
│   └── test_plugins.py        # pytest-mock、pytest-rerunfailures
└── report_assets/             # 报告插图与生成脚本
```

## 2. 运行方法

```bash
cd pytest_subarray_practice
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -v
```

只运行黑盒测试：

```bash
pytest -v -m blackbox
```

只运行白盒测试：

```bash
pytest -v -m whitebox
```

统计覆盖率（语句 + 分支）：

```bash
pytest --cov=src --cov-branch --cov-report=term-missing
```

## 3. 测试规模

| 类别 | 用例数 |
| --- | ---: |
| 黑盒：等价类划分 | 25 |
| 黑盒：边界值分析 | 12 |
| 黑盒：决策表法 | 4 |
| 黑盒：场景法 | 6 |
| 黑盒：输出契约 | 5 |
| 白盒测试 | 63 |
| **合计** | **115** |

当前结果：`115 passed`，被测程序语句覆盖率 `100%`，分支覆盖率 `100%`。

## 4. pytest 特性覆盖

| 特性 | 代码位置 | 说明 |
| --- | --- | --- |
| 参数化 | `tests/test_blackbox.py`、`tests/test_whitebox.py` | `@pytest.mark.parametrize`、`pytest.param(..., id=...)` |
| Fixture | `tests/conftest.py`、`optional_examples/conftest.py` | `call`、`typical_array`；function/module 作用域、依赖、yield 清理、usefixtures |
| Mark | `pytest.ini`、`tests/test_*.py`、`optional_examples/test_marks.py` | blackbox/whitebox/smoke/regression 自定义标记；skip/skipif/xfail/filterwarnings |
| Hook | `optional_examples/conftest.py` | `pytest_collection_modifyitems` 收集阶段调整用例顺序 |
| 插件 | `requirements.txt`、`optional_examples/test_plugins.py` | pytest-cov、pytest-html、pytest-xdist、pytest-rerunfailures、pytest-mock |

`optional_examples` 只用于演示进阶特性，不参与正式 115 条用例统计。
运行方式见 `optional_examples/README.md`，例如：

```bash
pytest optional_examples/test_fixture_scope.py -v
pytest optional_examples/test_marks.py -v
pytest optional_examples/test_plugins.py -v
pytest optional_examples -n 2
pytest optional_examples --html=optional_examples/report.html --self-contained-html
```

## 5. 被测接口

```python
from max_subarray import max_subarray_with_bans

result = max_subarray_with_bans(
    nums=[1, -2, 3, 4, -1, 5],
    min_len=1,
    max_len=6,
    banned=[],
)
# {'status': 'ok', 'total': 11, 'start': 2, 'end': 5,
#  'length': 4, 'subarray': [3, 4, -1, 5]}
```

无可行子数组时返回：

```python
{'status': 'none', 'total': None, 'start': None,
 'end': None, 'length': None, 'subarray': []}
```

## 6. 说明

- 输入参数非法时，程序抛出 `TypeError` 或 `ValueError`，测试中使用
  `pytest.raises` 验证。
- `subarray` 是切片副本，修改返回值不会影响入参。
- 白盒测试中的 `TestReferenceOracle` 使用独立的暴力实现作为测试预言，
  对 200 组确定性随机输入进行交叉验证。

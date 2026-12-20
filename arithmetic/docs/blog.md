# 第三次作业——四则运算题目生成器

| 这个作业属于哪个课程 | [班级链接](https://edu.cnblogs.com/campus/gdgy/Class56-Grade2024-CS) |
| --- | --- |
| 这个作业要求在哪里 | [作业要求](https://edu.cnblogs.com/campus/gdgy/Class56-Grade2024-CS/homework/15694) |
| 这个作业的目标 | 实现自动生成小学四则运算题目、计算答案和判卷的命令行程序 |
| 姓名 | 叶彦均 |
| 学号 | 3123004502 |
| GitHub 项目地址 | [arithmetic](https://github.com/im1530/SoftwareEngineering/tree/main/arithmetic) |
| 完成方式 | 本次作业由我独立完成，没有第二作者 |

GitHub 仓库：<https://github.com/im1530/SoftwareEngineering/tree/main/arithmetic>

## 一、PSP 预估

| PSP2.1 | Personal Software Process Stages | 预估耗时（分钟） |
| --- | --- | --- |
| Planning | 计划 |  |
| · Estimate | · 估计这个任务需要多少时间 | 20 |
| Development | 开发 |  |
| · Analysis | · 需求分析（包括学习新技术） | 30 |
| · Design Spec | · 生成设计文档 | 25 |
| · Design Review | · 设计复审 | 15 |
| · Coding Standard | · 代码规范 | 15 |
| · Design | · 具体设计 | 35 |
| · Coding | · 具体编码 | 120 |
| · Code Review | · 代码复审 | 25 |
| · Test | · 测试（自我测试、修改代码、提交修改） | 90 |
| Reporting | 报告 |  |
| · Test Report | · 测试报告 | 25 |
| · Size Measurement | · 计算工作量 | 15 |
| · Postmortem & Process Improvement Plan | · 事后总结，并提出过程改进计划 | 25 |
|  | **合计** | **440** |

## 二、题目理解与运行方式

### 2.1 题目要求

程序支持两种模式：

```bash
# 生成模式：生成 10 道题，数值范围为 10 以内（不含 10）
python main.py -n 10 -r 10

# 判卷模式：读取题目和答案，输出 Grade.txt
python main.py -e Exercises.txt -a Answers.txt
```

生成模式在当前目录写出 `Exercises.txt` 和 `Answers.txt`；判卷模式在当前目录写出 `Grade.txt`。`-r` 是生成模式的必填参数，缺失时会报错并打印帮助信息。

### 2.2 运行示例

一次运行生成的前几道题可能如下：

```text
1. (5 + 6) × 5 =
2. 6 × 4 =
3. (2’1/4 + 1/4) + 1’2/5 =
```

对应的答案文件：

```text
1. 55
2. 24
3. 3’9/10
```

判卷文件格式：

```text
Correct: 2 (1, 3)
Wrong: 1 (2)
```

### 2.3 规则落实

- 自然数取 `0` 到 `r-1`；分数和分数的分母取 `1` 到 `r-1`，所以所有原始数值都小于 `r`。
- 每道题用表达式树生成，运算符个数固定为 1~3 个，不会超过 3 个。
- 每个减法节点都检查 `e1 >= e2`，每个除法节点都检查结果满足 `0 < e1/e2 < 1`，因此中间过程和最终结果都不会出现负数，除法结果都是真分数。
- 一次运行生成的题目用规范化的表达式树去重；把 `+`、`×` 的左右子树排序，`-`、`÷` 保持顺序，只允许交换 `+`、`×` 的左右操作数，不错误地合并不同的结合方式。
- 支持一次生成 10,000 道题；实际 10,000 题生成约 0.24 秒。
- 答案使用 `fractions.Fraction` 精确计算，不经过浮点数。

带分数在输出时写成 `2’3/8`（与题目示例一致的弯引号）；读取时同时接受 `2’3/8`、`2'3/8` 等写法。

## 三、设计实现过程

### 3.1 代码组织

| 文件/模块 | 职责 |
| --- | --- |
| `main.py` | 命令行入口、参数校验、生成/判卷模式分发 |
| `arithmetic_app/expression.py` | 表达式树 `ExpressionNode`、求值、括号化输出、规范化去重 |
| `arithmetic_app/fraction_utils.py` | 整数/真分数/带分数的格式化与解析 |
| `arithmetic_app/generator.py` | 随机数、约束检查和题目生成 |
| `arithmetic_app/parser.py` | 词法分析、递归下降解析、题目行/答案行解析 |
| `arithmetic_app/grader.py` | 判卷、统计正确/错误编号、生成 Grade.txt 文本 |
| `arithmetic_app/file_io.py` | `Exercises.txt`、`Answers.txt`、`Grade.txt` 的读写 |
| `arithmetic_app/errors.py` | 可预期错误的异常体系 |
| `tests/` | 74 个单元测试 |
| `tools/` | 生成基准、去重基准、cProfile 图表脚本 |
| `docs/` | 博客、性能报告、覆盖率截图 |

### 3.2 类、函数与关系

本项目有：

- **3 个数据类**：`ExpressionNode`（表达式节点）、`Token`（词法单元）、`GradeResult`（判卷结果）。
- **4 个异常类**：`ArithmeticAppError`、`GenerationError`、`ParseError`、`FileError`。
- **1 个解析器类**：`_Parser`，用递归下降解析表达式。
- 约 20 个顶层函数（含 `main`），主要关系如下：
  - `main` 在生成模式调用 `generate_questions`，在判卷模式调用 `grade_files`。
  - `generate_questions` 调用 `random_operand`、`build_random_expression`，用 `ExpressionNode` 构造树，用 `canonical_key` 去重。
  - `grade_files` 调用 `read_lines`、`parse_exercise_line`、`parse_answer_line`，比较 `ExpressionNode.value` 和答案。
  - `format_fraction`、`parse_fraction` 被表达式输出、解析和判卷共同使用。

关键流程：

```text
main(argv)
 ├─ 生成模式: -n / -r
 │    ├─ generate_questions(count, range)
 │    │    ├─ random_operand / build_random_expression
 │    │    ├─ 检查减法非负、除法结果为真分数
 │    │    ├─ canonical_key → seen 集合
 │    │    └─ 返回题目列表
 │    ├─ write_questions
 │    │    ├─ Exercises.txt
 │    │    └─ Answers.txt
 │    └─ 参数缺失/非法 → 报错 + 帮助，返回 2
 ├─ 判卷模式: -e / -a
 │    ├─ read_lines
 │    ├─ parse_exercise_line / parse_answer_line
 │    ├─ 计算表达式精确值并比较
 │    └─ write_grade_file → Grade.txt
 └─ 文件/解析/生成错误 → 打印错误，返回 1
```

### 3.3 关键算法设计

**① 精确运算**

所有数值、答案和中间结果都使用 `Fraction`。这样 `1/6 + 1/8` 天然得到 `7/24`，不需要自己维护分子、分母，也不会出现浮点误差。

**② 表达式树**

一个题目是一棵二叉树：叶子是数字，内部节点是 `+ - × ÷`。树既保存了运算顺序，也让括号输出、运算符计数、规范化和求值都有统一入口。生成时先确定运算符个数（1~3），再递归分配左右子树的运算符个数，因此每道题一定不超过 3 个运算符。

**③ 约束检查**

`build_random_expression` 在构造每个节点时检查：

- 减法：`left.value >= right.value`；
- 除法：`right.value != 0`，并且 `0 < left.value / right.value < 1`；
- 不满足就返回 `None`，由调用者重试。

这样不需要先生成再“修复”，生成的树天然满足题目约束。

**④ 规范化去重**

对表达式树递归计算规范字符串：

- 叶子用 `N[分子/分母]`；
- `+`、`×` 把两个孩子节点的规范串按字典序排序后拼接；
- `-`、`÷` 保留左右顺序。

例如：

- `23 + 45` 和 `45 + 23` 的规范串相同；
- `6 × 8` 和 `8 × 6` 的规范串相同；
- `3 + (2 + 1)` 和 `1 + 2 + 3` 的规范串相同；
- `1 + 2 + 3` 和 `3 + 2 + 1` 的规范串不同。

这里只交换 `+`、`×` 的左右操作数，不把不同的结合方式都合并，正好对应题目给出的重复判定例子。

**⑤ 判卷**

判卷不直接相信 `Answers.txt`，而是：

1. 解析 `Exercises.txt` 中的表达式并重新计算正确答案；
2. 解析 `Answers.txt` 中的答案；
3. 用 `Fraction` 比较两个值；
4. 把题号分别加入 `correct` 或 `wrong`，按题号升序拼接成 `Grade.txt`。

### 3.4 错误处理

- 缺少 `-n`、`-r`、`-e` 或 `-a` 时，返回 2 并打印帮助；
- 题目数量或范围不是正整数时，返回 2；
- 文件读不到、表达式非法、编号重复、除数为 0 等可预期错误，返回 1 并输出简明错误；
- 生成失败（范围太小、无法产生足够多不重复题目）时，返回 1，且不会写出半成品题目文件。

## 四、性能分析

### 4.1 性能改进思路

最初的去重想法是用列表保存已经出现过的题目，生成每道新题时线性扫描列表。这样生成 `n` 道题要比较约 `n(n-1)/2` 次，是 O(n²)。

最终改为：

- 用 `ExpressionNode.canonical_key()` 得到规范串；
- 用 `set` 保存已经出现过的规范串；
- 每道新题只需一次平均 O(1) 的集合查询。

这样把主要复杂度从去重转移到了生成和随机数选择，并且 10,000 道题也能在 0.3 秒内完成。性能改进和复测大约花了 **20 分钟**。

### 4.2 cProfile 性能图

用 Python 的 `cProfile` 对生成 10,000 道题的过程采样，再用 `pstats` 排序、`matplotlib` 出图：

![cProfile 性能分析图](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/arithmetic/docs/performance_profile.png)

图中自身耗时最高的函数是：

| 函数 | 自身耗时（秒） |
| --- | --- |
| `random.py:242:_randbelow_with_getrandbits` | 0.1196 |
| `generator.py:28:build_random_expression` | 0.1058 |
| `random.py:291:randrange` | 0.1005 |
| `<string>:2:__init__` | 0.0615 |
| `generator.py:15:random_operand` | 0.0613 |
| `fractions.py:186:__new__` | 0.0539 |
| `expression.py:54:canonical_key` | 0.0517 |
| `random.py:332:randint` | 0.0422 |

可以看到，主要耗时集中在随机数选择和表达式树构造；去重用的集合查询没有进入热点，说明去重已经不是瓶颈。由于 `cProfile` 本身有采样开销，这次采样的总时间约 0.98 秒；不使用 profiler 的基准是 0.24 秒。

### 4.3 生成和去重基准

`tools/benchmark_generate.py` 的输出：

```text
generation (range=10, seed=2026)
n=100 unique=100 time=0.0030s
n=1000 unique=1000 time=0.0271s
n=10000 unique=10000 time=0.2429s

dedupe 10,000 canonical keys
list linear: 0.3987s unique=10000
set:         0.0007s unique=10000
```

- 生成 10,000 道题：约 **0.24 秒**，全部唯一；
- 仅对 10,000 个规范串做线性查重：约 0.40 秒；集合查重：约 0.0007 秒；
- 题目数量从 100 增加到 10,000 时，生成时间近似线性增长，没有出现 O(n²) 的明显退化。

## 五、关键代码说明

### 5.1 规范化去重

```python
def canonical_key(self) -> str:
    """生成去重用的规范形式：只允许交换 + 和 × 的左右操作数。"""
    if self.is_leaf:
        return f"N[{self.value.numerator}/{self.value.denominator}]"

    if self.op in ("+", "×"):
        first, second = sorted(
            (self.left.canonical_key(), self.right.canonical_key())
        )
        return f"{self.op}[{first},{second}]"
    return f"{self.op}[{self.left.canonical_key()},{self.right.canonical_key()}]"
```

- 叶子用最简分数表示，保证 `2/4` 和 `1/2` 规范化后相同；
- 只对 `+`、`×` 排序，`-`、`÷` 不排序；
- 递归处理子树，所以 `3 + (2 + 1)` 和 `1 + 2 + 3` 会得到同一规范串，而 `1 + 2 + 3` 和 `3 + 2 + 1` 不会。

### 5.2 生成约束

```python
op = rng.choice(OPERATORS)
if op == "-" and left.value < right.value:
    return None
if op == "÷":
    if right.value == 0 or not is_proper_fraction(left.value / right.value):
        return None
return ExpressionNode.binary(op, left, right)
```

- 减法不合法时整棵子树重新生成；
- 除法不仅检查除数不为 0，还检查结果在 `(0, 1)` 内；
- 因为约束在构造节点时检查，最终题目不需要额外修复。

### 5.3 生成与去重主循环

```python
seen: set[str] = set()
questions: list[ExpressionNode] = []

while len(questions) < count:
    operator_count = generator.randint(1, MAX_OPERATORS)
    node = build_random_expression(generator, range_limit, operator_count)
    if node is None:
        continue
    key = node.canonical_key()
    if key in seen:
        continue
    seen.add(key)
    questions.append(node)
```

- `seen` 是集合，查询和插入平均 O(1)；
- 生成数量、随机种子、最大尝试次数都可控；
- 范围太小导致无法继续时，会抛出 `GenerationError`，不会无限循环。

### 5.4 判卷比较

```python
for number in sorted(exercises):
    expected = exercises[number].value
    if answers.get(number) == expected:
        correct.append(number)
    else:
        wrong.append(number)
```

- 正确答案由题目表达式重新计算，不依赖答案文件；
- 答案缺失、答案错误都会进入 `wrong`；
- 输出时题号按升序排列，便于核对。

## 六、测试运行

### 6.1 测试规模与覆盖对象

| 测试文件 | 覆盖对象 | 用例数 |
| --- | --- | --- |
| `tests/test_fraction_utils.py` | 整数、真分数、带分数、解析异常 | 13 |
| `tests/test_expression.py` | 求值、运算符计数、规范化、交换律示例 | 10 |
| `tests/test_parser.py` | 优先级、括号、带分数、题目/答案行 | 18 |
| `tests/test_generator.py` | 约束、去重、一万道题、随机种子 | 8 |
| `tests/test_grader.py` | 正误统计、缺答案、重复编号、文件异常 | 9 |
| `tests/test_file_io.py` | 题目/答案写入、空行处理、写盘异常 | 5 |
| `tests/test_cli.py` | 两种模式、缺参数、非法输入、子进程启动 | 11 |
|  | **合计** | **74** |

运行：

```bash
python -m unittest discover -s tests -t .
python -m coverage run --branch -m unittest discover -s tests -t .
python -m coverage report -m --omit="tests/*"
```

74 个测试全部通过；`main.py` 和 `arithmetic_app` 的语句覆盖率、分支覆盖率均为 **100%**：

![单元测试覆盖率截图](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/arithmetic/docs/coverage_screenshot.png)

### 6.2 至少 10 个测试用例

| 编号 | 测试点 | 输入或操作 | 预期 |
| --- | --- | --- | --- |
| 1 | 带分数格式 | `Fraction(19, 8)` | 输出 `2’3/8` |
| 2 | 带分数解析 | `2’3/8`、`2'3/8` | 都得到 `19/8` |
| 3 | 分数加法 | `1/6 + 1/8` | `7/24` |
| 4 | 优先级 | `1 + 2 × 3` | `7` |
| 5 | 括号 | `(1 + 2) × 3` | `9` |
| 6 | 带分数运算 | `2’3/8 + 1/8` | `5/2` |
| 7 | 交换律重复 1 | `23 + 45` 与 `45 + 23` | 规范串相同 |
| 8 | 交换律重复 2 | `6 × 8` 与 `8 × 6` | 规范串相同 |
| 9 | 结合方式重复 | `3 + (2 + 1)` 与 `1 + 2 + 3` | 规范串相同 |
| 10 | 不同结合方式 | `1 + 2 + 3` 与 `3 + 2 + 1` | 规范串不同 |
| 11 | 生成约束 | 300 道、范围 10 | 运算符 1~3 个、无负数、除法结果都是真分数 |
| 12 | 万题规模 | 10,000 道、范围 10 | 题目数 10,000、规范串全部不同 |
| 13 | 判卷统计 | 3 题，1 题答案错误 | `Correct: 2 (...)`、`Wrong: 1 (...)` |
| 14 | 缺 `-r` | `python main.py -n 5` | 返回 2 并输出帮助 |
| 15 | 一次运行完成生成和判卷 | 同时给出 `-n/-r/-e/-a` | 3 题全部正确 |

### 6.3 测试代码样例

```python
def test_fraction_addition(self) -> None:
    """1/6 + 1/8 = 7/24。"""
    self.assertEqual(parse_expression("1/6 + 1/8").value, Fraction(7, 24))

def test_associative_example_is_duplicate(self) -> None:
    """3+(2+1) 与 1+2+3 视为重复。"""
    grouped = ExpressionNode.binary(
        "+", leaf(3), ExpressionNode.binary("+", leaf(2), leaf(1))
    )
    left_chain = ExpressionNode.binary(
        "+", ExpressionNode.binary("+", leaf(1), leaf(2)), leaf(3)
    )
    self.assertEqual(grouped.canonical_key(), left_chain.canonical_key())

def test_generate_10000_unique(self) -> None:
    """一次运行生成一万道题且全部不重复。"""
    questions = generate_questions(10000, 10, rng=random.Random(2026))
    self.assertEqual(len(questions), 10000)
    self.assertEqual(len({q.canonical_key() for q in questions}), 10000)
```

### 6.4 为什么可以确定程序正确

1. **答案精确**：全程使用 `Fraction`，测试直接比较分数值，不比较字符串或浮点数。
2. **独立计算**：判卷时重新解析题目并计算，不依赖 `Answers.txt`，避免“答案文件自己和自己比”。
3. **约束测试**：对 300 道生成题逐节点检查运算符个数、非负性、减法和除法约束，而不是只检查最终答案。
4. **去重测试**：直接用题目给出的重复/不重复例子测试规范串；另外生成 10,000 道题检查唯一性。
5. **端到端测试**：CLI 生成文件后再判卷，检查生成、答案、判卷三个环节的一致性；参数错误、缺文件、写盘失败也有测试。
6. **覆盖率**：运行时核心代码语句和分支覆盖率均为 100%，说明测试走到了生成、解析、判卷和错误分支。

## 七、PSP 实际耗时

| PSP2.1 | Personal Software Process Stages | 实际耗时（分钟） |
| --- | --- | --- |
| Planning | 计划 |  |
| · Estimate | · 估计这个任务需要多少时间 | 20 |
| Development | 开发 |  |
| · Analysis | · 需求分析（包括学习新技术） | 40 |
| · Design Spec | · 生成设计文档 | 25 |
| · Design Review | · 设计复审 | 15 |
| · Coding Standard | · 代码规范 | 15 |
| · Design | · 具体设计 | 40 |
| · Coding | · 具体编码 | 140 |
| · Code Review | · 代码复审 | 30 |
| · Test | · 测试（自我测试、修改代码、提交修改） | 110 |
| Reporting | 报告 |  |
| · Test Report | · 测试报告 | 30 |
| · Size Measurement | · 计算工作量 | 15 |
| · Postmortem & Process Improvement Plan | · 事后总结，并提出过程改进计划 | 30 |
|  | **合计** | **510** |

超出的部分主要在编码、测试和文档：本次是独立完成，生成器、解析器、判卷器、测试和性能分析都要自己衔接；规范化去重和“不同结合方式不算重复”的边界也花了不少时间。性能改进约 20 分钟，已计入编码和测试。

## 八、项目小结与协作复盘

### 8.1 成功之处

- 完整实现了生成、答案计算和判卷两个模式，`Exercises.txt`、`Answers.txt`、`Grade.txt` 格式符合要求。
- 用表达式树和 `Fraction` 统一处理计算、括号、格式化和判卷；答案精确。
- 去重规则严格按题目例子实现：只交换 `+`、`×` 的左右操作数，不把不同结合方式错误合并。
- 生成 10,000 道题约 0.24 秒，74 个测试全部通过，核心代码覆盖率 100%，`pylint` 10.00/10。

### 8.2 遇到的问题和教训

- 一开始最容易混淆的是“真分数”的表述：题目举例包含带分数，因此实现时同时支持真分数、假分数和带分数，并在除法节点上严格检查结果在 `(0, 1)` 内。
- 去重不能只比较字符串：要先确定表达式树结构，再在 `+`、`×` 节点排序；直接对字符串排序会破坏减法和除法的顺序。
- 带分数的引号在不同版本中可能是 `'` 或 `’`：输出使用题目示例中的 `’`，解析同时兼容两种写法。
- 测试随机生成器时，只断言“长度正确”不够，还要逐节点检查约束；这样生成的题目才真正满足题意。

### 8.3 关于独立完成和协作的复盘

本次作业按结对项目的要求设计，但实际由我一个人完成，所以文章开头只列了我自己的姓名、学号和 GitHub 地址，也没有虚构第二位同学的信息。因为没有搭档，我把“结对感受”改成了自我协作复盘：

- 我既是实现者，也是测试者和审查者；写完后重新从题目要求逐条核对，尤其是去重例子和除法结果。
- 如果以后与搭档合作，我会先把接口划清楚：一人负责生成与表达式树，一人负责解析与判卷，再共同补充边界测试；这样比两个人同时改同一模块更容易发现问题。
- 我也认识到，结对项目的价值不只是分工，更是让别人从不同角度检查“这个题目是否真的没有重复”“这个答案是否真的正确”。

### 8.4 提交记录

仓库按以下顺序提交：

- `feat: 实现四则运算题目生成器与判卷入口`
- `test: 补充 74 个单元测试和覆盖率报告`
- `perf: 增加生成基准与 cProfile 性能图表`
- `docs: 补充 README、博客和 PSP 说明`

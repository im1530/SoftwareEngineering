# 第三次作业：四则运算题目生成器（学号 3123004502）

本次作业由叶彦均独立完成。运行时代码只使用 Python 3 标准库。

## 运行方式

在 `arithmetic/` 目录下执行：

```bash
# 生成题目：n 道题，数值范围 [0, r)
python main.py -n 10 -r 10

# 判卷：读取题目和答案，输出 Grade.txt
python main.py -e Exercises.txt -a Answers.txt
```

生成模式会写入当前目录的 `Exercises.txt` 和 `Answers.txt`；判卷模式会写入当前目录的 `Grade.txt`。

## 题目规则

- 自然数、分数和带分数；`-r 10` 表示数值小于 10（不含 10）。
- 运算符为 `+`、`-`、`×`、`÷`，最多 3 个运算符。
- 计算过程中不出现负数；`e1 - e2` 要求 `e1 >= e2`。
- `e1 ÷ e2` 的结果必须是真分数（`0 < 结果 < 1`）。
- 一次运行生成的题目不重复；按 `+`、`×` 交换律比较，但不合并不同的结合方式：
  - `3 + (2 + 1)` 与 `1 + 2 + 3` 视为重复；
  - `1 + 2 + 3` 与 `3 + 2 + 1` 不视为重复。
- 带分数输出使用弯引号 `’`，例如 `2’3/8`；输入解析同时接受 `’` 和英文单引号 `'`。

## 目录

```text
arithmetic/
├── main.py                       # 命令行入口
├── requirements.txt              # 运行时无第三方依赖
├── requirements-dev.txt          # pylint / coverage / matplotlib
├── arithmetic_app/
│   ├── expression.py             # 表达式树、求值、规范化去重
│   ├── fraction_utils.py         # 分数/带分数格式化和解析
│   ├── generator.py              # 随机生成、约束检查
│   ├── parser.py                 # 题目/答案解析
│   ├── grader.py                 # 判卷和 Grade.txt
│   ├── file_io.py                # 文件读写
│   └── errors.py                 # 异常体系
├── tests/                        # 74 个单元测试
├── tools/                        # 基准测试和 cProfile 图表
└── docs/                         # 博客、性能图、覆盖率报告
```

## 测试与质量

```bash
python -m unittest discover -s tests -t .
python -m coverage run --branch -m unittest discover -s tests -t .
python -m coverage report -m --omit="tests/*"
python -m pylint main.py arithmetic_app tests tools
```

- 74 个测试全部通过；
- 运行时核心代码语句覆盖率和分支覆盖率均为 100%；
- `pylint` 评分 10.00/10。

## 性能

`range=10`、随机种子 2026 的生成基准：100 题约 0.003 s，1,000 题约 0.027 s，10,000 题约 0.24 s。去重使用 `set`，相比 `list` 线性查重从 O(n²) 降为平均 O(1)。

```bash
python -m tools.benchmark_generate
python -m tools.make_performance_chart
```

完整设计、性能分析、测试、PSP 和总结见 [docs/blog.md](docs/blog.md)。

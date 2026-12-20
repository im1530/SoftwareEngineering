# 第一次个人编程作业——论文查重

| 这个作业属于哪个课程 | [班级链接](https://edu.cnblogs.com/campus/gdgy/Class56-Grade2024-CS) |
| --- | --- |
| 这个作业要求在哪里 | [作业要求](https://edu.cnblogs.com/campus/gdgy/Class56-Grade2024-CS/homework/15693) |
| 这个作业的目标 | 完成个人项目：论文查重 |
| 学号 | 3123004502 |
| 入口程序 | `3123004502/main.py` |
| 开发语言 | Python 3（运行时只使用标准库） |

GitHub 仓库：<https://github.com/im1530/SoftwareEngineering/tree/main/3123004502>

## 一、PSP 预估

| PSP2.1 | Personal Software Process Stages | 预估耗时（分钟） |
| --- | --- | --- |
| Planning | 计划 |  |
| · Estimate | · 估计这个任务需要多少时间 | 15 |
| Development | 开发 |  |
| · Analysis | · 需求分析（包括学习新技术） | 30 |
| · Design Spec | · 生成设计文档 | 20 |
| · Design Review | · 设计复审 | 15 |
| · Coding Standard | · 代码规范 | 15 |
| · Design | · 具体设计 | 30 |
| · Coding | · 具体编码 | 90 |
| · Code Review | · 代码复审 | 20 |
| · Test | · 测试（自我测试、修改代码、提交修改） | 70 |
| Reporting | 报告 |  |
| · Test Report | · 测试报告 | 25 |
| · Size Measurement | · 计算工作量 | 10 |
| · Postmortem & Process Improvement Plan | · 事后总结，并提出过程改进计划 | 20 |
|  | **合计** | **360** |

## 二、计算模块接口的设计与实现

### 2.1 运行方式

```bash
python main.py <原文文件> <抄袭版论文文件> <答案文件>
```

程序从命令行读取三个绝对路径：原文、抄袭版论文、答案文件；把重复率以保留两位小数的浮点数写入答案文件，例如 `0.80`。

### 2.2 代码组织

| 文件/目录 | 职责 |
| --- | --- |
| `main.py` | 命令行入口：校验参数、串联流程、异常转退出码 |
| `papercheck/reader.py` | 读文件、自动识别编码、提取 GitHub HTML 正文 |
| `papercheck/text.py` | NFKC、转小写、去标点空白，只保留有效字符 |
| `papercheck/similarity.py` | n-gram 频次统计、余弦相似度、加权总分 |
| `papercheck/writer.py` | 分数夹取、四舍五入到两位小数、写答案 |
| `papercheck/errors.py` | 可预期异常的异常体系 |
| `tests/` | 38 个单元测试，覆盖正常路径和异常路径 |
| `tools/` | 官方样例运行、性能分析、规范化耗时对比 |
| `docs/` | 性能图、覆盖率报告、代码质量报告和本文 |

核心算法尽量写成纯函数：`reader` 和 `writer` 负责文件 I/O，`similarity` 不碰磁盘，方便单元测试和性能分析。运行时（`main.py` 和 `papercheck`）只有 `reader`/`writer` 两处 `open`，不会读写命令行以外的文件；`tools/` 只是本地分析工具，不参与评测。

### 2.3 类与函数

- 异常类 4 个：`PaperCheckError`、`FileReadError`、`AnswerWriteError`、`EmptyTextError`。
- HTML 辅助类 1 个：`_HTMLTextParser`，负责在普通 HTML 兜底路径中收集文本。
- 核心函数：`read_text`、`normalize_text`、`similarity`、`similarity_details`、`count_ngrams`、`cosine_similarity`、`format_score`、`write_answer`、`main`。

核心算法没有复杂的类层次；流程短、函数职责单一，测试时可以逐层验证。

### 2.4 关键流程

```text
main(argv)
 ├─ 参数个数 != 3 ───────────────► 打印用法，返回 2
 ├─ read_text(原文) ──► _decode_bytes → HTML 提取/清洗
 ├─ read_text(抄袭版) ─► _decode_bytes → HTML 提取/清洗
 ├─ normalize_text(两份文本)
 ├─ similarity_details(original, copied)
 │    ├─ _active_orders：只选两边都存在的 1~4 阶
 │    ├─ count_ngrams：Counter 统计片段频次
 │    └─ cosine_similarity：频次向量余弦
 ├─ similarity：按权重 0.30/0.30/0.25/0.15 加权
 ├─ write_answer(答案文件, score)
 └─ 任何可预期错误 ──────────────► 打印错误，返回 1
```

### 2.5 算法关键

1. **文本规范化**：先做 Unicode NFKC，再转小写，最后用 `[\W_]+` 删除标点、空白和下划线，只保留字母、数字和汉字等有效字符。
2. **n-gram 频次向量**：把规范化后的字符流切成相邻 `n` 个字符的片段，用 `Counter` 统计**频次**，而不是只记录“是否出现”。例如 `aaaa` 中的 `aa` 出现 3 次。
3. **余弦相似度**：对每一阶 `n`，计算两个频次向量的夹角余弦：

   ```text
   cos(A, B) = Σ_g A(g) × B(g) / (|A| × |B|)
   ```

4. **1~4 阶加权**：一阶看单字、二阶看相邻双字、三/四阶看更长的局部结构；权重为 0.30、0.30、0.25、0.15。低阶对增删改更鲁棒，高阶对无关文本区分更明显。
5. **短文本动态阶数**：只使用双方都存在的 n-gram 阶数，避免“只有一个字时相似度被空的高阶拉低”的问题；同一段短文本仍能得到 1.00。
6. **HTML 与编码处理**：官方样例中有 GitHub 页面；程序优先从 `td.blob-code` 单元格提取正文，否则去掉标签/脚本/样式，并在中文为主的页面里过滤英文导航噪声。读取时依次尝试 UTF-8、GB18030、UTF-16，并去除 BOM 和 NUL。

官方样例结果：

| 样例 | 相似度 |
| --- | --- |
| `orig_0.8_add.txt` | 0.7952 |
| `orig_0.8_del.txt` | 0.8029 |
| `orig_0.8_dis_1.txt` | 0.9540 |
| `orig_0.8_dis_10.txt` | 0.8402 |
| `orig_0.8_dis_15.txt` | 0.6408 |

增删版本接近 0.80，乱序程度增加时相似度单调下降；这与样例文件名表达的修改程度一致。

### 2.6 独到之处

- **零第三方运行时依赖**：只使用 Python 标准库，`requirements.txt` 不需要安装第三方包；在不能联网的评测环境中更稳。
- **HTML 正文提取**：不是简单地“去掉所有标签”，而是优先识别 GitHub 代码页的 `blob-code` 单元格，减少导航栏、脚本和样式对相似度的干扰。
- **编码兼容**：支持 UTF-8、GB18030、UTF-16 和 BOM；读取失败时不会把乱码当成正文。
- **答案文件保护**：输入读取失败时不会覆盖已有答案；答案路径是目录或不可写时给出明确错误。
- **测试与质量**：38 个单元测试，核心代码语句覆盖率和分支覆盖率均为 100%，`pylint` 评分为 10.00/10。

## 三、计算模块接口部分的性能改进

### 3.1 性能分析工具和图表

Python 环境使用 `cProfile` 采样，再用 `pstats` 排序；下面的图由 `cProfile` 的结果绘制（PyCharm 的 Profiler 也基于 `cProfile`）：

![cProfile 性能分析图](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/3123004502/docs/performance_profile.png)

测试负载是一对 30 万 / 约 24 万字符的合成文本，便于稳定复现。

### 3.2 消耗最大的函数

`cProfile` 按自身耗时排序的主要函数：

| 函数 | 自身耗时（秒） |
| --- | --- |
| `_collections._count_elements`（Counter 统计） | 0.7767 |
| `similarity.py:21:<genexpr>`（n-gram 切片生成器） | 0.5099 |
| `builtins.sum` | 0.2817 |
| `dict.get` | 0.2320 |
| `similarity.py:32:<genexpr>`（余弦点积） | 0.2165 |

结论：瓶颈在**n-gram 频次统计和切片**，不在文件读写，也不在余弦公式本身。这不是凭感觉猜的，而是先 profile 再定位的。

### 3.3 改进思路

| 优化点 | 改进前 | 改进后 | 效果 |
| --- | --- | --- | --- |
| 文本规范化 | 逐字符调用 `isalnum()` | 预编译正则 `[\W_]+`，在 C 层完成替换 | 30 万字符约 0.0593s → 0.0138s（约 4.3×） |
| 一阶 n-gram | 走通用切片生成器 | `Counter(text)` 快速路径 | 减少一次全量切片 |
| 短文本 | 固定统计 1~4 阶 | 只统计双方都存在的阶数，再按有效权重归一化 | 短文本相似度语义更合理 |

性能改进大约花了 **20 分钟**：先用 cProfile 找出热点，再做规范化和一阶快速路径，最后复测确保相似度结果不变。

### 3.4 实际运行表现

- 官方样例单次运行约 **35–39 ms**，远低于 5 秒上限；
- 30 万字符压力测试约 **2.39 s**，峰值内存约 **72 MiB**，低于 2048 MB 上限；
- 5 个官方样例的输出与预期趋势一致（增删约 0.80，乱序 0.95/0.84/0.64）。

## 四、计算模块部分单元测试展示

### 4.1 测试文件与覆盖对象

| 测试文件 | 覆盖对象 | 用例数 |
| --- | --- | --- |
| `tests/test_similarity.py` | n-gram、余弦、规范化、答案格式 | 7 |
| `tests/test_reader.py` | UTF-8/GB18030/UTF-16、BOM、HTML 提取、读取异常 | 12 |
| `tests/test_cli.py` | 参数、成功路径、异常退出、答案保护、子进程入口 | 9 |
| `tests/test_edge_cases.py` | 短文本、越界值、空频次、写入失败 | 10 |
|  | **合计** | **38** |

### 4.2 测试代码示例

**① 手算验证余弦值**（不是只断言“在 0~1 之间”）：

```python
def test_hand_computed_bigram_cosine(self) -> None:
    first = count_ngrams("甲乙甲乙", 2)
    second = count_ngrams("甲乙乙甲", 2)
    expected = 3 / math.sqrt(15)
    self.assertAlmostEqual(cosine_similarity(first, second), expected, places=12)
```

**② 验证频次保留多重集**：

```python
def test_ngram_counts_keep_multiplicity(self) -> None:
    self.assertEqual(count_ngrams("aaaa", 2), {"aa": 3})
```

**③ 验证 GitHub HTML 正文提取**：

```python
def test_extracts_github_blob_cells(self) -> None:
    page = (
        "<html><body><div>GitHub navigation</div>"
        '<table><tr><td class="blob-code">第一段</td></tr>'
        '<tr><td class="blob-code"><span>第二段</span></td></tr>'
        "</table></body></html>"
    )
    path.write_text(page, encoding="utf-8")
    self.assertEqual(read_text(str(path)), "第一段\n第二段")
```

**④ 验证失败时保护已有答案**：

```python
def test_missing_input_keeps_existing_answer(self) -> None:
    self.answer.write_text("keep\n", encoding="utf-8")
    code, message = self._run(
        [str(self.original), str(self.root / "missing.txt"), str(self.answer)]
    )
    self.assertEqual(code, 1)
    self.assertIn("不存在", message)
    self.assertEqual(self.answer.read_text(encoding="utf-8"), "keep\n")
```

### 4.3 测试数据构造

所有测试数据都在 `tempfile` 临时目录中动态生成，不依赖外部文件：

- 用 `write_text` / `write_bytes` 生成 UTF-8、GB18030、UTF-16、带 BOM 的文本；
- 用小型 HTML 片段模拟 GitHub `blob-code` 页面和普通网页；
- 用 `unittest.mock` 模拟 `Path.read_bytes` / `Path.write_text` 的 `OSError`；
- 用 `mock.patch` 模拟内部异常，验证兜底分支；
- 测试结束自动清理临时目录，可重复运行、换机器也能运行。

### 4.4 运行方式与覆盖率

```bash
python -m unittest discover -s tests -t .
python -m coverage run --branch -m unittest discover -s tests -t .
python -m coverage report -m --omit="tests/*"
```

38 个测试全部通过；`main.py` 和 `papercheck` 的语句覆盖率和分支覆盖率均为 **100%**（`if __name__` 入口行用 `# pragma: no cover` 排除，入口本身由子进程测试验证）：

![单元测试覆盖率截图](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/3123004502/docs/coverage_screenshot.png)

## 五、计算模块部分异常处理说明

### 5.1 异常体系与设计目标

| 异常/情况 | 设计目标 | 对应场景 | 单元测试样例 |
| --- | --- | --- | --- |
| `FileReadError` | 输入不可用时明确提示，且不破坏已有答案 | 文件不存在、路径是目录、读盘失败、编码无法识别 | `test_missing_input_keeps_existing_answer` |
| `EmptyTextError` | 没有有效字符时不给出没有意义的分数 | 空文件、纯标点文件 | `test_empty_input_returns_error` |
| `AnswerWriteError` | 写不进去时明确报错，不能“看起来成功了” | 答案路径是目录、磁盘不可写 | `test_write_answer_directory_raises` |
| 参数个数错误 | 阻止越界访问并提示正确用法 | 0/1/2/4 个参数 | `test_argument_count_errors` |
| 未预期异常 | 不把堆栈抛给评测机 | 内部异常、读盘故障 | `test_broad_exception_is_caught` |

退出码约定：`0` 正常，`1` 运行期错误，`2` 参数个数错误。

### 5.2 异常处理代码

```python
try:
    original = normalize_text(read_text(original_path))
    copied = normalize_text(read_text(copied_path))
    score = similarity(original, copied)
    write_answer(answer_path, score)
except PaperCheckError as exc:
    print(f"错误：{exc}", file=sys.stderr)
    return 1
except OSError as exc:
    print(f"错误：{exc}", file=sys.stderr)
    return 1
except Exception as exc:  # 兜底，保证不向评测机抛堆栈
    print(f"错误：{exc}", file=sys.stderr)
    return 1
```

读取失败时不会写答案，因此已有答案不会被覆盖；写入失败时会给出明确错误，而不是留下半成品。

### 5.3 典型测试样例

**① 文件不存在：不覆盖已有答案**

```python
def test_missing_input_keeps_existing_answer(self) -> None:
    self.answer.write_text("keep\n", encoding="utf-8")
    code, message = self._run(
        [str(self.original), str(self.root / "missing.txt"), str(self.answer)]
    )
    self.assertEqual(code, 1)
    self.assertIn("不存在", message)
    self.assertEqual(self.answer.read_text(encoding="utf-8"), "keep\n")
```

**② 纯标点：规范化后为空**

```python
def test_empty_input_returns_error(self) -> None:
    empty = self.root / "empty.txt"
    empty.write_text("。。。！？", encoding="utf-8")
    code, _ = self._run([str(self.original), str(empty), str(self.answer)])
    self.assertEqual(code, 1)
```

**③ 答案路径是目录**

```python
def test_write_answer_directory_raises(self) -> None:
    with tempfile.TemporaryDirectory() as temp:
        with self.assertRaises(AnswerWriteError):
            write_answer(temp, 0.5)
```

**④ 参数个数错误**

```python
def test_argument_count_errors(self) -> None:
    for args in ([], ["a"], ["a", "b"], ["a", "b", "c", "d"]):
        code, message = self._run(args)
        self.assertEqual(code, 2)
        self.assertIn("用法", message)
```

**⑤ 未知编码与读盘失败**

```python
def test_unrecognized_encoding_raises(self) -> None:
    path = self.root / "broken.bin"
    path.write_bytes(b"\x81")
    with self.assertRaises(FileReadError):
        read_text(str(path))

def test_read_bytes_oserror_is_wrapped(self) -> None:
    path = self.root / "x.txt"
    path.write_text("内容", encoding="utf-8")
    with mock.patch.object(Path, "read_bytes", side_effect=OSError("设备不可用")):
        with self.assertRaises(FileReadError):
            read_text(str(path))
```

## 六、PSP 实际耗时

| PSP2.1 | Personal Software Process Stages | 实际耗时（分钟） |
| --- | --- | --- |
| Planning | 计划 |  |
| · Estimate | · 估计这个任务需要多少时间 | 15 |
| Development | 开发 |  |
| · Analysis | · 需求分析（包括学习新技术） | 40 |
| · Design Spec | · 生成设计文档 | 20 |
| · Design Review | · 设计复审 | 10 |
| · Coding Standard | · 代码规范 | 15 |
| · Design | · 具体设计 | 35 |
| · Coding | · 具体编码 | 100 |
| · Code Review | · 代码复审 | 25 |
| · Test | · 测试（自我测试、修改代码、提交修改） | 90 |
| Reporting | 报告 |  |
| · Test Report | · 测试报告 | 25 |
| · Size Measurement | · 计算工作量 | 10 |
| · Postmortem & Process Improvement Plan | · 事后总结，并提出过程改进计划 | 25 |
|  | **合计** | **410** |

超出预估的部分主要在需求分析、编码和测试：官方样例的 HTML 噪声、编码兼容和异常路径比一开始想的多，测试和覆盖率也花了额外时间。

## 七、总结

- **结果**：官方样例增删版本约 0.80，乱序版本 0.95/0.84/0.64；38 个单元测试全部通过，核心代码覆盖率 100%，`pylint` 10.00/10。
- **性能**：官方样例单次约 35–39 ms；30 万字符压力测试约 2.39 s、峰值约 72 MiB，满足 5 秒/2048 MB 限制。
- **不足**：这是字面相似度，不理解语义；权重是在官方样例上校准的；如果要做语义级查重，需要引入词向量/语义模型，但那会增加依赖和网络要求。
- **提交记录**：仓库按“基础功能 → 扩展功能 → 性能分析 → 文档”分多次提交，提交信息见 GitHub 仓库历史。

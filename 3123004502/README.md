# 第一次个人编程作业——论文查重（学号 3123004502）

## 运行方式

```bash
python main.py <原文文件> <抄袭版论文文件> <答案文件>
```

运行时只依赖 Python 3 标准库；`requirements.txt` 不需要安装任何第三方包。

## 结果示例

| 官方样例 | 相似度 |
| --- | --- |
| `orig_0.8_add.txt` | 0.7952 |
| `orig_0.8_del.txt` | 0.8029 |
| `orig_0.8_dis_1.txt` | 0.9540 |
| `orig_0.8_dis_10.txt` | 0.8402 |
| `orig_0.8_dis_15.txt` | 0.6408 |

官方样例单次运行约 35–39 ms；30 万字符压力测试约 2.39 s、峰值约 72 MiB。

## 目录

```text
3123004502/
├── main.py                 # 命令行入口
├── requirements.txt        # 运行时无第三方依赖
├── requirements-dev.txt    # pylint / coverage / matplotlib
├── papercheck/
│   ├── reader.py           # 编码识别、HTML 正文提取
│   ├── text.py             # NFKC、去标点、保留有效字符
│   ├── similarity.py       # 字符 1~4 阶 n-gram + 余弦
│   ├── writer.py           # 两位小数与答案写入
│   └── errors.py           # 异常体系
├── tests/                  # 38 个单元测试
├── tools/                  # 样例运行、cProfile、规范化 benchmark
└── docs/
    ├── blog.md             # 课程博客完整稿
    ├── performance_profile.png
    ├── coverage_screenshot.png
    └── coverage.txt / pylint.txt
```

## 测试与质量

```bash
python -m unittest discover -s tests -t .
python -m coverage run --branch -m unittest discover -s tests -t .
python -m coverage report -m --omit="tests/*"
python -m pylint main.py papercheck tests tools
```

- 38 个测试全部通过；
- 核心代码语句覆盖率、分支覆盖率均为 100%；
- `pylint` 评分 10.00/10。

## 设计说明

- 输入：命令行给出原文、抄袭版论文、答案文件三个绝对路径。
- 规范化：Unicode NFKC → 小写 → 去掉标点、空白和下划线。
- 相似度：字符 1~4 阶 n-gram 频次向量的余弦，按 0.30 / 0.30 / 0.25 / 0.15 加权。
- 短文本：只使用双方都存在的 n-gram 阶数，再按有效权重归一化。
- 输入兼容：UTF-8、GB18030、UTF-16、BOM；GitHub 页面优先提取 `td.blob-code` 正文。
- 异常：输入不可用、空文本、答案写入失败都会转成明确错误和退出码，失败时不覆盖已有答案。

完整的设计、性能分析、测试和异常处理说明见 [docs/blog.md](docs/blog.md)。

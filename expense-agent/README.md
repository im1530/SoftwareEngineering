# 报销核查智能体（精简版 v0.1）

第四次作业：构建一个“能说会做”的智能体。本次由叶彦均（3123004502）独立完成。

本项目**基于已经完成的 `expense-audit-system`**，把其中“AI 核查 Agent”抽成一个可独立运行的本地精简版：保留自然语言对话、ReAct 工具调用、只读核查、工具调用上限、报告与轨迹；暂时去掉 MySQL/Redis、Chroma 向量检索、FastAPI/Vue、OCR/完整工作流等重组件，留给后续优化作业逐步接回。

> 没有修改 `expense-audit-system` 本身；完整项目仍是最终目标版本。

## 快速开始

```bash
cd expense-agent
python -m pip install -r requirements.txt
cp .env.example .env
# 在 .env 中填入自己的 DEEPSEEK_API_KEY

# 交互式多轮对话
python main.py

# 单次问答
python main.py -q "帮我核查 21 号报销单，重点看为什么被退回。"
```

本项目在开发时复用了本机 `expense-audit-system/backend/.env` 中的 DeepSeek 配置；该密钥不会进入 Git。本仓库只提交 `.env.example`。

## 它能做什么

- 自然语言提问（“能说”）：直接问某张报销单为什么被退回、发票金额为什么不一致、是否存在重复报销。
- 调用工具（“会做”）：

| 工具 | 作用 |
| --- | --- |
| `list_expenses` | 列出当前演示数据中的单据 |
| `get_expense_overview` | 查看单据、明细和已有规则命中 |
| `search_policy` | 在 33 条制度条款中做本地关键词/二元组检索 |
| `find_similar_expenses` | 查找同人、同日、同类别、同金额的历史明细 |
| `get_approval_trail` | 查看审批层级、状态和意见 |
| `check_invoice_duplicate` | 检查同一提交人的发票号是否重复 |

- 多轮对话记忆：使用 LangGraph `MemorySaver`，同一 thread 内保留上下文。
- 只做调查取证：最终只给核查报告和建议，不输出“通过/驳回/付款”的决定。
- 每轮最多 4 次工具调用，由 `ToolBudget` 硬限制；工具结果由服务端数据返回，不依赖模型编造。

## 代码结构

```text
expense-agent/
├── main.py                     # 交互式/单次问答入口
├── requirements.txt
├── requirements-dev.txt
├── .env.example
├── data/
│   ├── expenses.json           # 6 张本地演示单据（含明细、规则命中、审批）
│   └── expense_policy.md       # 从完整项目复用的 33 条制度条款
├── expense_agent/
│   ├── config.py               # .env 配置
│   ├── dataset.py              # 单据/制度加载与本地检索
│   ├── operations.py           # 六个只读查询的纯函数实现
│   ├── tools.py                # LangChain 工具包装 + ToolBudget
│   ├── graph.py                # DeepSeek + LangGraph ReAct + 多轮记忆
│   ├── chat.py                 # 命令行渲染与交互
│   └── errors.py
├── tests/                      # 43 个单元测试
└── docs/
    ├── blog.md                 # 第四次作业博客（Agent 说明文档）
    ├── demo_multiturn.txt      # 21 号单据两轮真实模型演示
    └── demo_budget.txt         # 25 号单据工具预算打满的演示
```

## 业务流

```text
用户自然语言问题
    ↓
main.py / chat.py
    ↓
LangGraph ReAct Agent ←→ DeepSeek（OpenAI 兼容接口）
    ↓ tool call
list_expenses / get_expense_overview / search_policy /
find_similar_expenses / get_approval_trail / check_invoice_duplicate
    ↓
本地 expenses.json + expense_policy.md
    ↓
工具结果 → 模型继续判断（最多 4 次）→ 最终核查报告 + 工具轨迹
```

## “向下处理”清单

| 完整项目 `expense-audit-system` | 本次精简版 |
| --- | --- |
| MySQL + Redis | 本地 JSON |
| Chroma 向量检索 | 关键词 + 字符二元组检索 |
| FastAPI + Vue 前端 | 命令行 |
| OCR、文档提取、规则引擎 | 数据中预置 `rule_hits` 和票面金额 |
| 登录、角色、权限、审计落库 | 单用户本地演示 |
| ReAct Agent + 只读工具 | 保留 |
| 工具调用预算 | 保留（每轮 4 次） |
| 多轮上下文 | 增加 `MemorySaver` |

后续优化作业可以逐步把完整项目里的 MySQL/Chroma/前端/权限/OCR/预算/审计接回来，或者把六个工具暴露成 MCP server；本版是那条路线的可运行基线。

## 测试与质量

```bash
python -m unittest discover -s tests -t .
python -m pylint main.py expense_agent tests
```

当前 43 个单元测试通过，`pylint` 10.00/10。测试覆盖数据加载、制度检索、六个工具操作、工具额度、消息解析、多轮切片、CLI 命令、配置和错误分支；模型调用在真实演示中单独验证，单元测试不消耗 API。

## 相关文档

- 完整项目：[im1530/expense-audit-system](https://github.com/im1530/expense-audit-system)
- 本作业博客/Agent 说明文档：[docs/blog.md](docs/blog.md)
- GitHub 本项目：[SoftwareEngineering/expense-agent](https://github.com/im1530/SoftwareEngineering/tree/main/expense-agent)

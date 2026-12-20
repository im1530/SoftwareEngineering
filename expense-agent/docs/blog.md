# 第四次作业——构建一个能说会做的报销核查智能体

| 这个作业属于哪个课程 | [班级链接](https://edu.cnblogs.com/campus/gdgy/Class56-Grade2024-CS) |
| --- | --- |
| 这个作业要求在哪里 | [作业要求](https://edu.cnblogs.com/campus/gdgy/Class56-Grade2024-CS/homework/16760) |
| 这个作业的目标 | 构建一个能说会做的智能体，并为最后大项目打基础 |
| 姓名 | 叶彦均 |
| 学号 | 3123004502 |
| GitHub 项目地址 | [expense-agent](https://github.com/im1530/SoftwareEngineering/tree/main/expense-agent) |
| 完成方式 | 本次作业由我独立完成，没有第二作者 |

GitHub 仓库：<https://github.com/im1530/SoftwareEngineering/tree/main/expense-agent>

参考/基线项目：[expense-audit-system](https://github.com/im1530/expense-audit-system)

## 一、需求描述

### 1.1 要解决的问题

这次要构建一个“能说会做”的智能体。“能说”是能理解用户的自然语言问题；“会做”是能自己决定调用只读工具、读取单据/制度/审批数据，再给出可核对的结论。

我没有另起一个和最终项目无关的题目，而是把已经完成的 [expense-audit-system](https://github.com/im1530/expense-audit-system) 中的 **AI 核查 Agent** 抽出来，做一个可以独立运行的 **精简版 v0.1**。它面向的场景是：

> 用户用中文询问某张报销单为什么被退回、发票金额为什么和明细不一致、是否存在重复报销等问题；Agent 自行查单据、查制度、查历史单、查审批轨迹和发票号，输出核查报告和工具轨迹，但不替审批人做最终决定。

### 1.2 目标与边界

- 只做**调查取证**，不修改单据、不写审批结论、不做付款决定。
- 保留完整项目里 ReAct Agent 的核心：工具调用、系统提示词、只读工具、报告 + 轨迹。
- 因为这是作业的精简基线，先去掉 MySQL/Redis、Chroma 向量库、FastAPI/Vue、OCR 和完整规则引擎；这些留给后续优化作业逐步接回。
- **没有修改**已经完成的 `expense-audit-system`，完整项目仍是最终目标版本。

本次目标可以概括为：

| 维度 | 本次 v0.1 |
| --- | --- |
| 对话 | 中文自然语言问答 |
| 行动 | 6 个只读工具 + 真实 DeepSeek 工具调用 |
| 记忆 | `MemorySaver` 支持同一会话多轮上下文（加分项） |
| 安全 | 每轮最多 4 次工具调用；不输出审批决定 |
| 数据 | 6 张本地演示单据 + 33 条制度条款 |
| 形态 | 命令行，后续可接回完整项目的前端/数据库 |

## 二、业务流描述

```text
用户问题（中文）
    │
    ▼
main.py / chat.py
    │
    ▼
LangGraph ReAct Agent  ◄──────────────────────►  DeepSeek（OpenAI 兼容接口）
    │                                               │
    │ tool call                                     │ 计划 / 观察 / 汇总
    ▼                                               │
list_expenses · get_expense_overview · search_policy
find_similar_expenses · get_approval_trail · check_invoice_duplicate
    │
    ▼
本地 data/expenses.json + data/expense_policy.md
    │
    ▼
工具结果（JSON）→ 模型继续判断（最多 4 次工具调用）
    │
    ▼
最终核查报告 + 工具轨迹 + token 统计
```

具体步骤：

1. 用户输入自然语言问题，例如“帮我核查 21 号报销单，重点看为什么被退回”。
2. 系统先把问题交给 ReAct Agent；模型根据系统提示决定先调用哪个工具。
3. 工具执行后把单据、制度条款、审批记录、历史相似单或发票查重结果以 JSON 返回。
4. 模型根据工具结果继续决定下一步；达到 4 次工具预算或信息足够时停止。
5. 模型输出中文核查报告：已核实事实、疑点、对应制度条款、建议审批人核对事项。
6. 系统同时打印工具轨迹，便于复核“结论是从哪些数据查出来的”。
7. 同一 thread 中，下一轮问题会带上上一轮上下文，因此可以继续追问“它缺少哪些凭证？对应哪条制度？”。

这个流程的重点是：**结论必须能回到工具结果和制度原文**，而不是模型凭记忆编造。

## 三、实现说明

### 3.1 技术栈和代码结构

- Python 3.12（也兼容 3.13）
- LangGraph `create_react_agent` 负责 ReAct 循环
- `langchain-openai` 的 `ChatOpenAI` 接入 DeepSeek 的 OpenAI 兼容接口
- `python-dotenv` 读取本地 `.env`
- DeepSeek 模型：`deepseek-flash`
- 单元测试使用 Python 标准库 `unittest`

题目推荐使用 MCP 或兼容框架。本版选择 LangGraph ReAct（兼容的 Agent 框架）先跑通 Agent 闭环；六个工具已经封装成独立函数，后续优化可以把它们暴露成 MCP server，再让 Agent 端通过 MCP 客户端调用，业务逻辑不需要重写。

```text
expense-agent/
├── main.py                     # 交互式/单次问答入口
├── requirements.txt
├── requirements-dev.txt
├── .env.example                # 只提交模板，不提交真实 key
├── data/
│   ├── expenses.json           # 6 张演示单据（明细、规则命中、审批）
│   └── expense_policy.md       # 33 条制度条款
├── expense_agent/
│   ├── config.py               # .env 和模型配置
│   ├── dataset.py              # 数据加载、制度条款解析和本地检索
│   ├── operations.py           # 六个只读查询
│   ├── tools.py                # LangChain 工具包装 + ToolBudget
│   ├── graph.py                # DeepSeek + ReAct + MemorySaver
│   ├── chat.py                 # 命令行渲染和交互
│   └── errors.py
├── tests/                      # 43 个单元测试
└── docs/
    ├── blog.md                 # 本文
    ├── demo_multiturn.txt      # 真实模型两轮演示
    └── demo_budget.txt         # 工具预算打满的演示
```

### 3.2 六个只读工具

| 工具 | 输入 | 返回 |
| --- | --- | --- |
| `list_expenses` | 无 | 单据编号、标题、提交人、金额、状态 |
| `get_expense_overview` | `expense_id` | 单据概览、明细、已有规则命中 |
| `search_policy` | `query` | 命中的制度条款、分数、关键词 |
| `find_similar_expenses` | `expense_id` | 同提交人、同日期、同类别、同金额的其他明细 |
| `get_approval_trail` | `expense_id` | 审批层级、状态、审批人、意见、时间 |
| `check_invoice_duplicate` | `expense_id` | 同一提交人其他单据中的相同发票号 |

所有工具都只读，不写文件、不修改数据。工具返回统一是 JSON 字符串，模型可以直接阅读，也方便人工复核。

### 3.3 Agent 核心

**① ReAct 循环**

`graph.py` 用 `create_react_agent` 把 DeepSeek、系统提示词和六个工具装配起来。模型自己决定调用顺序，例如先看单据概览，再查制度，再查审批轨迹；如果工具返回“票据缺失”，再去找对应条款。

**② 系统提示词**

系统提示词明确：

- 你只是核查 Agent，不做审批决定；
- 先用工具核实，再下结论；
- 不要编造单据内容、金额、条款编号；
- 每轮最多调用 4 次工具；
- 最终输出“已核实事实、疑点、对应条款、建议核对事项”。

**③ 工具调用上限**

`ToolBudget` 每轮最多放行 4 次工具调用。模型如果调用更多，工具会返回“本轮工具调用次数已达上限”，模型必须在报告里说明哪些核查没有完成。这个上限直接来自完整项目的设计：避免模型为了“凑步骤”反复读取数据，也控制 token/费用。

**④ 多轮对话记忆**

`MemorySaver` 以 `thread_id` 保存消息。同一会话中，第二轮问题可以引用第一轮已经查到的单据、规则命中和制度条款；CLI 的 `/reset` 会生成新的 thread，清空上下文。

**⑤ 本地数据与制度检索**

- 单据：`data/expenses.json`，共 6 张，包含单据、明细、规则命中、审批记录。
- 制度：`data/expense_policy.md`，共 33 条，来自完整项目的 v1.3 制度文件。
- 检索：本版不用向量库，而是把中文问题切成字符二元组，再结合每条制度的 `keywords` 做简单打分；这是为了把完整项目的 Chroma RAG 暂时替换掉，留下后续优化空间。

### 3.4 与完整项目的关系（向下处理）

| 完整项目 `expense-audit-system` | 本次 v0.1 |
| --- | --- |
| MySQL + Redis | 本地 JSON |
| Chroma 向量检索 + embedding | 关键词/字符二元组检索 |
| FastAPI + Vue 前端 | 纯命令行 |
| OCR、文档提取、完整规则引擎 | 数据中预置 `rule_hits` 和票面金额 |
| 登录、角色、权限、审计落库 | 单用户本地演示 |
| ReAct Agent + 只读工具 | 保留 |
| 工具调用预算 | 保留（每轮 4 次） |
| 审批/结算/通知工作流 | 本版不涉及 |
| 多轮上下文 | 增加 `MemorySaver` |

这样处理的好处是：作业阶段能快速跑通“能说 + 会做”的 Agent 闭环，后续优化作业可以按模块把完整项目的能力接回来，而不是一次性把整个系统搬进作业仓库。

### 3.5 测试和质量

```bash
python -m unittest discover -s tests -t .
python -m pylint main.py expense_agent tests
```

- 43 个单元测试通过；
- 覆盖数据加载、制度检索、六个工具、工具额度、消息解析、多轮切片、CLI 命令、配置和错误分支；
- `pylint` 10.00/10；
- 单元测试不调用真实模型；真实模型调用在下面的示例中单独验证。

本次已经实现“多轮对话记忆”加分项；模型调用使用 DeepSeek 外部 API，但业务工具目前仍接本地 JSON。外部数据库、前端和语音暂未实现，作为后续优化方向。

## 四、使用示例（功能演示）

### 4.1 启动

```bash
cd expense-agent
python main.py
```

启动后可直接输入自然语言，也可以用 `-q` 单次提问：

```bash
python main.py -q "帮我核查 21 号报销单，重点看为什么被退回、问题出在哪里。"
```

### 4.2 示例一：核查 21 号单据

用户：

```text
你> 帮我核查 21 号报销单，重点看为什么被退回、问题出在哪里。
```

Agent 调用了 4 个工具：

```text
[工具] get_expense_overview({'expense_id': 21})
[工具] get_approval_trail({'expense_id': 21})
[工具] search_policy({'query': '报销必须提供发票，未取得发票需填写无票说明，票据不齐全如何处理'})
[工具] find_similar_expenses({'expense_id': 21})
```

最终报告的关键内容：

- 21 号单据为“9月广州出差差旅费报销”，金额 2140.50 元，状态 `pending`；两条明细分别是高铁票 860.50 元和住宿费 1280.00 元，**均没有发票号、没有发票金额、没有无票说明**。
- 规则命中 `check_invoice_missing`（发票缺失提醒，warn）；审批轨迹显示李经理已 `rejected`，意见是“票据不齐全，请补充后重新提交”。
- 直接对应的制度是 **2.5 条**：明细未上传发票/有效凭证、未填写发票号且未填写无票说明的，应要求报销人补正后再审批；补正路径对应 **2.2 条**（合法有效发票或行程单、支付记录等凭证）和 **2.3 条**（无票说明）。
- Agent 还发现一个数据异常：审批动作时间（2026-10-29 15:28:48）早于提交时间（2026-10-29 15:29:18）约 30 秒，而单据状态是 `pending`；报告提醒核对“是否重新提交后沿用了旧审批记录、状态是否同步”。这条不在规则命中里，是 Agent 根据工具结果自己比对出来的。
- 报告最后给出补正建议，并明确说明“以上为核查取证结果，不含审批决定”。

完整轨迹在 [docs/demo_multiturn.txt](https://github.com/im1530/SoftwareEngineering/blob/main/expense-agent/docs/demo_multiturn.txt)。

### 4.3 示例二：多轮追问

紧接着问：

```text
你> 它缺少哪些凭证？对应哪条制度？
```

这一轮没有重新调用工具，而是使用上一轮对话中已经查到的单据和制度上下文，直接回答：

- 两条明细（高铁票 860.50 元、住宿费 1280.00 元）合计 2140.50 元，全部缺少发票或有效凭证、发票号为空、发票金额为空、无票说明未填；
- 直接依据是 **2.5 条**；
- 补正依据是 **2.2 条**和 **2.3 条**，并区分了高铁票可补行程单/支付记录与酒店住宿原则上应补正式发票的差异；
- 最后说明发票查重、票面金额校验需要补齐凭证后再做。

这次追问验证了多轮记忆：同一 `thread_id` 下，第二轮不需要重复调用工具就能接着第一轮的证据回答。完整两轮输出在 [docs/demo_multiturn.txt](https://github.com/im1530/SoftwareEngineering/blob/main/expense-agent/docs/demo_multiturn.txt)。

### 4.4 示例三：25 号单据的发票金额异常

`data/expenses.json` 里还有一张 25 号单据：票面金额 34.50 元，明细报销金额 1200.00 元，规则命中了 `check_invoice_amount`（high）。

当用户问“核查 25 号，重点看发票金额、规则命中和审批情况”时，Agent 会：

- 读取单据概览和规则命中；
- 检索到 **2.2 条**（发票金额不得低于对应明细的报销金额）和 **2.4 条**（发票内容与明细相符）；
- 指出 34.50 与 1200.00 的差额、审批轨迹为空、招待餐说明缺少客户/事由/人数等疑点；
- 因为这个问题的要求超过了“每轮 4 次工具”的预算，工具额度打满后，Agent 会在报告中明确列出未能执行的发票查重/相似单比对，而不是假装已经查过。

完整输出在 [docs/demo_budget.txt](https://github.com/im1530/SoftwareEngineering/blob/main/expense-agent/docs/demo_budget.txt)。这也展示了工具预算上限的边界：它可以防止无限调用，但会让模型在信息不足时显式说明“未完成项”。

## 五、GitHub 链接

<https://github.com/im1530/SoftwareEngineering/tree/main/expense-agent>

代码、数据、测试和演示记录都在 `SoftwareEngineering/expense-agent/` 下；完整项目仍在单独的 [expense-audit-system](https://github.com/im1530/expense-audit-system) 仓库中，本次没有修改它。

## 六、小组分工

本次原为小组作业，但实际由我一个人完成，没有其他组员。我一个人承担了：

- 梳理需求，确定“向下处理”的范围：保留 ReAct Agent，去掉 MySQL/Chroma/前端等重组件；
- 设计本地演示数据（6 张单据、33 条制度）和 6 个只读工具；
- 实现 LangGraph ReAct、DeepSeek 接入、多轮 `MemorySaver`、工具预算；
- 实现 CLI、配置文件、异常处理和 43 个单元测试；
- 运行真实模型两轮示例，整理 Agent 说明文档和博客。

因此不存在第二个人之间的分工；也没有虚构组员信息。

## 七、每个小组成员的心得

**叶彦均（3123004502）**

这次我最大的感受是：Agent 的关键不是“把问题丢给模型”，而是把工具、数据、提示词和边界一起设计好。模型很会写报告，但如果工具返回的数据不完整，或者模型不知道“只能查当前单据”，它就容易编造。这次我用工具预算、只读工具、系统提示词和“未完成项必须说明”的约束，让报告尽量回到可核对的数据上。

另一个收获是“向下处理”的取舍。完整项目已经有 MySQL、Chroma、FastAPI、Vue 等完整能力，但一次作业不需要把全部东西搬过来。把这些重组件暂时拿掉，保留 Agent 核心，既能在有限时间内做出可运行、可演示的版本，也给后续优化作业留了清晰的路线：先接回数据库和 RAG，再接前端、权限、审计、OCR，最后再考虑 MCP、语音等加分项。

还有一个实际问题是工具调用次数。模型看到“核查发票金额 + 规则命中 + 审批情况”时，会想查很多东西；4 次上限会让它少查几项。我的处理是让它如实报告“哪些没查完”，而不是把没查的说成查过了。这个边界对真实业务很重要。

## 八、后续优化方向

这套 v0.1 是后续优化作业的基线，计划按以下顺序逐步接回完整项目：

1. 用 SQLite/MySQL 替换本地 JSON，接入单据、审批和审计数据；
2. 用完整项目的 33 条制度 + Chroma/embedding RAG 替换关键词检索；
3. 接入 OCR、文档提取和规则引擎，让 `rule_hits` 从预置数据变成实时计算；
4. 接回 FastAPI + Vue 前端、登录/角色/权限和审计落库；
5. 把六个只读工具暴露为 MCP server，并考虑语音输入/输出；
6. 用完整项目的评测集和预算/限流机制评估 Agent 的正确率、工具调用次数和成本。

在最终大项目中，这些能力会逐步合回已经完成的 `expense-audit-system`；本次作业只保留它最核心、最可演示的 Agent 闭环。

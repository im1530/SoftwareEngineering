# 智审报销第二次团队作业——原型设计+概要设计

| 作业所属课程 | [班级链接](https://edu.cnblogs.com/campus/gdgy/Class56-Grade2024-CS) |
| --- | --- |
| 作业要求 | [作业要求](https://edu.cnblogs.com/campus/gdgy/Class56-Grade2024-CS/homework/16784) |
| 作业的目标 | 在已完成 AI 报销审核系统的基础上，完成高保真原型设计、系统概要设计、UML 设计和数据库设计，为后续优化与最终验收提供设计基线 |
| 团队名称 | 智审报销 |
| 团队成员学号-名字 | 3123004502-叶彦均 |

项目代码：<https://github.com/im1530/expense-audit-system>

本作业文档：<https://github.com/im1530/SoftwareEngineering/tree/main/team-project-2>

## 一、原型设计（40%）

### 1.1 原型方案与工具说明

本次原型以**已经完成的 Vue 3 前端**为高保真原型，覆盖登录、工作台、报销单、审批、AI 轨迹、报表和两阶段结算；后端管理端没有现成截图的部分，用**静态 HTML 交互原型**补齐用户、部门、规则、审批流四个页面。

**需要如实说明**：本次没有 Modao / Axure 账号，因此没有使用这两款专用原型工具，而是采用“已完成 Vue 前端截图 + 静态 HTML 管理端原型”的替代方案。它比线框图更接近真实产品，但不完全满足“必须使用 Axure / Modao”的字面要求；后续如有账号可把页面迁移到 Modao/Axure。

- 原型在线预览：<https://htmlpreview.github.io/?https://github.com/im1530/SoftwareEngineering/blob/main/team-project-2/prototype/index.html>
- 原型源码：[team-project-2/prototype/index.html](https://github.com/im1530/SoftwareEngineering/blob/main/team-project-2/prototype/index.html)

### 1.2 原型页面清单与交互/规则说明

| 页面 | 角色 | 关键交互 | 业务规则/说明 |
| --- | --- | --- | --- |
| 登录 | 公开 | 登录、首登强制改密、AI 授权 | OAuth2 表单登录；JWT；首登强制改密；AI 影像识别需单独授权 |
| 工作台 | 登录用户 | 查看统计、最近单据、AI 授权 | 角色决定菜单；工作台只展示有权限的数据 |
| 我的报销 | employee | 筛选/分页、查看、提交、撤回、撤销、新建 | 草稿可编辑；提交后进入审批；金额由明细 DB SUM 重算 |
| 新建报销 | employee | 多明细、附件上传、保存草稿、提交 | 提交前规则预检；附件有类型/大小限制，文件按年月分目录 |
| 报销详情 | 有权限用户 | 查看明细、发票、AI 结论、审批轨迹、支付/结算 | AI 只给建议；最终决定由审批人做 |
| 审批中心 | manager/finance/boss | 待办/已办、通过/驳回、查看 AI 结论 | 只有对应角色可见；驳回必须填写意见 |
| AI 轨迹 | 有权限用户 | 查看节点耗时、token、引用、凭证结论 | 引用只接受本轮检索到的连续原文；失败显示降级标记 |
| 统计报表 | finance/boss/admin | 总览/按月/部门/类别、导出 | 金额为 Decimal 字符串；报表按 submitted_at；草稿不混入月报 |
| 结算 | finance/提交人 | 财务登记 → 提交人确认领取 | 两阶段结算；站内通知；操作受状态和权限约束 |
| 用户管理 | admin | 筛选、建号、改角色/部门、重置密码、启停 | 首个管理员保护；初始密码首登强制改密；停用前检查关联 |
| 部门管理 | admin | 建改、启停、设置负责人 | 负责人从 manager 角色选；部门名称唯一 |
| 规则管理 | admin | CRUD、JSON 配置校验、启停 | 金额类区间不能重叠；规则 block 不可被模型降级 |
| 审批流管理 | admin | 多级角色编排、默认流、启停 | 层级连续、角色白名单、默认流唯一；被引用时不能删除 |

### 1.3 前台应用原型

以下页面来自已经完成的 Vue 前端（高保真截图）：

| 登录 | 工作台 |
| --- | --- |
| ![登录](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/prototype/login.png) | ![工作台](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/prototype/dashboard.png) |

| 报销详情 | AI 轨迹 |
| --- | --- |
| ![报销详情](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/prototype/detail.png) | ![AI 轨迹](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/prototype/trace.png) |

| 统计报表 | 结算 |
| --- | --- |
| ![统计报表](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/prototype/reports.png) | ![结算](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/prototype/settlement.png) |

以下为静态交互原型补充的关键前台页面：

| 我的报销 | 新建报销 | 审批中心 |
| --- | --- | --- |
| ![我的报销](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/prototype/expense-list.png) | ![新建报销](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/prototype/expense-submit.png) | ![审批中心](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/prototype/approval-center.png) |

### 1.4 后台管理原型

| 用户管理 | 部门管理 |
| --- | --- |
| ![用户管理](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/prototype/admin-users.png) | ![部门管理](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/prototype/admin-departments.png) |

| 规则管理 | 审批流管理 |
| --- | --- |
| ![规则管理](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/prototype/admin-rules.png) | ![审批流管理](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/prototype/admin-flows.png) |

### 1.5 原型中的关键设计

- 前台用真实页面截图，保持 Element Plus 的视觉风格；管理端用同一套深色侧栏和浅色卡片风格。
- 原型可点击切换页面；管理端支持筛选、新建弹窗、审批中心 Tab 等交互。
- 原型里的规则说明直接关联制度/业务规则，例如“规则 block 不可被模型降级”“引用必须是本轮原文连续片段”“金额由明细 DB SUM 重算”。
- 无 Modao/Axure 账号，使用已完成 Vue 前端 + 静态 HTML 管理端替代；此点不隐瞒。

## 二、概要设计（40%）

> 完整细节见两份 PDF：`智审报销_系统设计说明书.pdf` 与 `智审报销_数据库设计说明书.pdf`。本节给出架构、UML 和数据库设计的核心内容。

### 2.1 系统总体架构

![系统总体架构](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/architecture.png)

系统按用户层、前端层、接入层、应用与智能层、数据与基础设施层分层。前端 Vue 3 通过 Nginx 访问 FastAPI；后端将规则、制度检索、AI 预审、ReAct 核查、凭证识别、结算、报表和管理端拆成 service 模块；数据层使用 MySQL、Redis、Chroma、文件存储和 DeepSeek。该分层让“确定性规则、可解释 RAG、模型补位、人工决策”这几件事各自可测、可替换。

### 2.2 模块划分

| 模块 | 设计内容 |
| --- | --- |
| 前端 | Vue 3 + Element Plus + Pinia + Vue Router + Vite；用户端/管理端；13 个页面 |
| API 层 | FastAPI；/api/v1；报销、审批、附件、报表、AI、Agent、管理端 |
| 规则引擎 | 类别限额、缺票、重复、跨期；规则命中留存证据；block 优先 |
| 制度 RAG | 33 条制度；BM25/Chroma；按费用类型/角色/金额过滤；引用校验 |
| AI 预审 | LangGraph 六节点：load → document → rule → rag → risk → decision；失败降级 |
| ReAct 核查 | 5 个只读工具；最多 4 步；服务端绑定 expense_id；报告+轨迹 |
| 数据/基础设施 | MySQL、Redis、Chroma/ONNX、Celery、文件存储、备份/保留期 |

### 2.3 用例图

![系统用例图](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/use-case.png)

### 2.4 活动图

![报销审核活动图](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/activity.png)

### 2.5 类图

![核心领域类图](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/class-diagram.png)

### 2.6 时序图

![AI 预审时序图](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/sequence-ai-review.png)

### 2.7 协作图（对象协作/消息传递）

![AI 预审对象协作图](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/collaboration-ai-review.png)

### 2.8 数据库设计

#### ER 图

![核心数据库 ER 图](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-2/assets/er-diagram.png)

#### 关系数据模型（核心表）

| 表 | 主键 | 关键外键/引用 | 说明 |
| --- | --- | --- | --- |
| users | id | department_id → departments.id | 用户名/邮箱唯一；角色枚举 |
| departments | id | manager_id → users.id | 部门名称唯一；负责人可空 |
| expenses | id | user_id → users.id；flow_id → approval_flows.id；department_id；registered_by | expense_no 唯一；状态枚举 |
| expense_items | id | expense_id → expenses.id；category_id → categories.id | 金额 DECIMAL；日期/发票号 |
| categories | id | — | code 唯一；单次限额 |
| approval_flows | id | — | levels JSON；默认流唯一性由服务保证 |
| approvals | id | expense_id；approver_id → users.id；flow_id → approval_flows.id | 层级/状态/意见 |
| rules | id | — | 类型/动作/级别/JSON 配置 |
| expense_rule_hits | id | expense_id → expenses.id | 规则命中快照 |
| ai_review_logs | id | expense_id → expenses.id；triggered_by → users.id | AI 审计/token/降级 |
| agent_investigations | id | expense_id → expenses.id；created_by → users.id | 报告/轨迹 |
| workflow_runs / workflow_steps | id | run_id → workflow_runs.id | 预审运行与节点审计 |

完整 21 张表的关系模型、关键字段和 LangGraph 检查点表见《数据库设计说明书》。

#### 对象关系映射

| Python 模型/对象 | 数据库表 | 说明 |
| --- | --- | --- |
| User | users | 用户账号、角色、部门、AI 授权 |
| Department | departments | 部门与负责人 |
| Expense | expenses | 报销主单 |
| ExpenseItem | expense_items | 报销明细 |
| Category | categories | 费用类别与限额 |
| ApprovalFlow / Approval | approval_flows / approvals | 审批流模板与记录 |
| Rule / ExpenseRuleHit | rules / expense_rule_hits | 规则定义与命中快照 |
| AiReviewLog / AgentInvestigation | ai_review_logs / agent_investigations | AI 预审与 ReAct 核查记录 |
| WorkflowRun / WorkflowStep | workflow_runs / workflow_steps | 工作流运行与节点审计 |
| Attachment / DocumentExtraction | attachments / document_extractions | 附件与凭证识别 |

### 2.9 后端设计展示

- 后端采用 FastAPI + SQLAlchemy + MySQL + Redis + Celery + LangGraph + Chroma；按 API / service / model / schema / workflow / rag / agent 分层。
- AI 预审的时序和对象协作分别见 2.6、2.7；接口域、异常结构、限流、降级和安全设计见系统设计说明书。
- 核心约束：规则优先、引用校验、AI 失败降级、只读 Agent、工具上限、服务端绑定 expense_id、审计与预算。

### 2.10 设计验收指标

| 类别 | 指标/证据 |
| --- | --- |
| 后端 | 507 个离线单测；约 80 个 REST 接口；11 个迁移 |
| 前端 | 13 个页面（含 4 个管理端）；30 个单测 |
| 评测 | 96 条标注案例；68 条要求引用；制度检索核心条款覆盖 100% |
| 评测 | 剔除 4 条 ai_fallback 后决策一致率/风险等级 100%，高危漏放 0 |
| 评测 | 60 条独立双标：58/60 一致，κ=0.9495（95%CI 0.8705–1.0000） |
| 部署 | Docker Compose、Nginx/systemd、健康检查；CI |

## 三、团队协作记录（20%）

### 3.1 预期开发计划（周级）

| 周 | 时间 | 目标 | 里程碑/产出 |
| --- | --- | --- | --- |
| 1 | 2026-10-26 ~ 11-01 | 选题与需求分析 | 需求分析初稿、角色/流程/制度范围 |
| 2 | 2026-11-02 ~ 11-08 | 原型与概要设计 | 原型、系统设计、UML/数据库设计初稿 |
| 3 | 2026-11-09 ~ 11-15 | 后端核心与规则/RAG | 报销/审批/规则、制度检索、接口与单测 |
| 4 | 2026-11-16 ~ 11-22 | AI 预审、Agent、前端 | LangGraph 预审、ReAct 核查、Vue 管理端 |
| 5 | 2026-11-23 ~ 11-29 | 测试、评测与部署 | 507 后端 + 30 前端单测、96 条评测、Docker/Nginx |
| 6 | 2026-11-30 ~ 12-06 | 文档与验收 | 系统设计/数据库设计说明书、最终报告 |

> 这是团队（一人）实际执行的周级计划；部分工作与后续优化交叉进行，因此时间比课程节点更靠后。本文按“已完成系统的事实”写，不把未实现项写成已完成。

### 3.2 分工安排

| 角色 | 负责人 | 负责内容 | 产出 |
| --- | --- | --- | --- |
| PM/需求/制度 | 叶彦均 | 需求整理、制度拆条、范围/验收口径 | 需求分析、制度条款、项目计划 |
| 后端 | 叶彦均 | FastAPI、报销/审批/规则/RAG/AI/Agent、数据库 | 后端代码、接口、507 单测 |
| 前端 | 叶彦均 | Vue 3 页面、管理端、交互与权限菜单 | 13 个页面、30 个前端单测 |
| 测试/评测 | 叶彦均 | 离线单测、契约测试、96 条评测、双标 | 测试报告、评测指标 |
| 部署/运维 | 叶彦均 | Docker、Nginx/systemd、备份/保留期 | 部署文档、可运行环境 |
| 文档 | 叶彦均 | 需求、系统设计、数据库设计、原型说明 | 设计文档、博客 |

### 3.3 协作过程记录与 GitHub 贡献

- 本次是**一人团队**，没有第二作者；不虚构团队合照/视频，也不虚构第二人的贡献。
- 协作过程以 GitHub 提交记录和迭代记录为准：最终项目 49 次提交，作业仓库 16+ 次提交（截至本次作业）。
- 最终项目贡献记录：<https://github.com/im1530/expense-audit-system/commits/main>
- 作业文档贡献记录：<https://github.com/im1530/SoftwareEngineering/commits/main>
- 项目管理：本次使用 GitHub 仓库的提交记录、迭代表和需求/设计文档作为轻量项目管理手段；没有额外使用专业项目管理平台（如 Jira/语雀项目），不做“已使用专业平台”的加分声明。

### 3.4 协作中的问题与改进

- 一人团队的最大问题是缺少第二个人从用户视角挑战设计；因此我在需求/设计阶段明确写出“没有真实企业访谈/真实企业数据”的边界，后续应补用户调研。
- 原型工具要求与现有资产不匹配：没有 Modao/Axure 账号，最终用已完成 Vue 前端 + 静态管理端替代；后续应把页面迁移到专用工具并保留交互。
- 单 worker、Chroma/LangGraph 检查点的并发边界在部署文档中明确；这是后续多 worker 优化的输入。

## 四、文档与链接

- GitHub 团队仓库：<https://github.com/im1530/SoftwareEngineering/tree/main/team-project-2>
- 系统设计说明书（PDF）：<https://github.com/im1530/SoftwareEngineering/blob/main/team-project-2/智审报销_系统设计说明书.pdf>
- 数据库设计说明书（PDF）：<https://github.com/im1530/SoftwareEngineering/blob/main/team-project-2/智审报销_数据库设计说明书.pdf>
- 原型在线预览：<https://htmlpreview.github.io/?https://github.com/im1530/SoftwareEngineering/blob/main/team-project-2/prototype/index.html>
- 最终项目代码：<https://github.com/im1530/expense-audit-system>

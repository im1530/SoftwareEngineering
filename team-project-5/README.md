# 把不确定做成确定——2026秋软工实践团队总结博客

> 团队：智审报销 ｜ 成员：叶彦均-3123004502 ｜ 最终项目：expense-audit-system

![团队总结封面](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-5/assets/cover.png)

这是一篇团队总结，也是**一人团队**里唯一成员的学期回顾。我没有队友可以互相推着走，所以这学期最大的课题不是“怎么把功能做多”，而是**怎么在没有第二个人检查的情况下，把自己的判断变成可以验证、可以交付的东西**。

> 以下为唯一组员 **叶彦均-3123004502** 的学期回顾；没有虚构其他成员。

## 一、学期回顾

### 1.1 我原本对软件工程课的想象，和实际发生了什么

开学时，我对这门课的想象很朴素：几个人组成一个团队，写一个能跑的项目，最后做一次演示。真正走完一学期后，我发现软件工程的重心并不在“写代码”本身，而在代码之外：

- 需求到底解决谁的什么问题，哪些事情明确不做；
- 系统边界、数据结构、接口、失败路径怎么定义；
- 怎么让测试、评测、部署和文档证明“它是对的”；
- 当 AI 能生成代码以后，什么还应该由人负责。

**达到期待的部分**：我独立完成了一个从需求、设计、开发、测试到部署都能跑通的项目——`expense-audit-system`；最终有 512 个后端单测、30 个前端单测、81 个 REST 接口，形成了制度 RAG、规则引擎、LangGraph 预审和 ReAct 核查 Agent 这条完整的 AI 审核链路。

**没有达到的部分**：没有真实企业用户访谈和真实企业数据，没有多人团队的评审和协作，也没有正式答辩和线上公网部署。这些不是“没时间做”就能解释的——项目本身是课程原型，一人团队也缺少外部视角，所以我把它写成边界，而不是包装成“已上线/已验证”。

### 1.2 这门课的投入与产出

课程从 **2026-09-09** 开始，基本每两周一个作业节点；以下时间按阶段**估算**，不是精确工时。

**代码量**（按最终项目 Git 文件统计，不含依赖、生成文件和文档）：

- 最终项目约 **5.1 万行**，其中生产代码约 3.2 万行（后端 app + 前端 src），测试/脚本/迁移约 2 万行；
- 三次个人编程作业另约 **1.1 万行**；
- 合计约 **6.2 万行**。

我所在的项目名称是 **智审报销——AI Agent 财务报销审核系统（expense-audit-system）**。团队只有我一人，我承担了需求分析、系统设计、后端、前端、测试、部署和技术文档的全部角色。

| 作业 | 对应阶段 | 估算时间 |
| --- | --- | --- |
| 第一次团队作业 | 团队展示、选题与需求分析 | 14h |
| 第二次团队作业 | 原型设计与概要设计 | 18h |
| 第一次团队项目作业 | Alpha 冲刺 | 30h |
| 第二次团队项目作业 | Beta 冲刺 | 28h |
| 第三次团队项目作业 | 项目收尾、证据包与发布 | 26h |
| 第四次团队项目作业 | 文档归档与学期总结 | 24h |

| 累计时间 | 实际周均时间 | 预计周均时间 |
| --- | --- | --- |
| 约 140h | 约 9.3h | 约 10h |

> 时间说明：按 2026-09-09 至 2026-12-24、约 15 周折算；主要投入集中在项目后期和 Alpha/Beta 冲刺。

### 1.3 令我最印象深刻的一次作业

**没有正式答辩，所以最深刻的是 Beta 冲刺的最后阶段。**

Beta 冲刺不是再加一个页面，而是要把“审核证据”收成一份可下载、可核对的东西：一张报销单的规则命中、AI 结论与引用、工作流节点、ReAct 核查、审批、结算和凭证结论，要能在一份文件里讲清楚，同时不能把 `raw_response`、票据原图和手机号邮箱导出去。

那次我新增了审核证据包服务、接口和前端按钮，补了 5 个测试，最后跑到 **512 个后端单测、30 个前端单测全部通过**。过程中还发现了一个此前没暴露的问题：详情页的 `onTriggerReview` 被一段注释块误包住，按钮存在但函数不可用；修好后重新构建前端才确认。那一刻我意识到：**“功能在”不等于“链路通”，“测试过”不等于“页面上真的能用”**。最后一公里不是堆功能，而是把证据链和验证链闭合。

## 二、总结收获

### 2.1 每次团队项目实践中的经验与故事

**第一次团队作业：先定义问题，再定义功能。**

一开始我想的是“做一个报销审核系统”，真正写需求时才发现这句话太大。后来把它拆成报销单生命周期、审批链、制度条款、规则检查、AI 预审、凭证、结算和报表几个部分，并明确“不做真实企业财务系统、不替人做最终审批决定”。作为一人团队，我没有用“访谈了用户”这种话装饰需求分析，而是把“没有真实企业数据”写成限制。这个阶段最大的收获是：**需求文档的价值，不是把功能列全，而是把边界写清楚。**

**第二次团队作业：先画图，再写代码。**

第二次作业做原型、系统设计和数据库设计。我把用户角色、用例、活动流程、AI 预审时序、对象协作和 ER 关系都画了一遍，再据此拆模块和表。画图的过程很不“出活”，但它逼着我提前回答：AI 预审的输入从哪来？规则命中怎么存？审批和结算怎么关联？**图不是装饰，是把“想当然”变成契约。**

**Alpha 冲刺：规则优先，模型补位。**

Alpha 阶段做的是 AI 预审和 ReAct 核查。我最深的体会是：不能让 LLM 自由决定结论，而是让它补充规则覆盖不到的疑点。最终系统把规则命中作为确定性结论、把制度引用限定在本轮检索到的原文连续片段、LLM 失败时降级到规则兜底；ReAct Agent 只读、最多 4 步、工具绑定 `expense_id`，不能越权改单。

我们做了 96 条评测和 60 条独立双标，这些数字没有证明系统完美，但能让我知道：**AI 工程不是“接一个模型”，而是“让不可靠的模型在可控边界里工作”。**

**Beta 冲刺：最后一公里是证据。**

Beta 阶段做证据包、补测试、修详情页预审触发问题、同步文档并发布 `v1.1.0`。这时我越来越清楚：一个系统能不能被信任，取决于能否把证据拿出来、核对、归档和复查。审核证据包把分散在多个页面和表里的结论收成一份 Markdown/JSON，支持按人/角色权限导出，并明确不导出敏感字段。

一人团队没有第二个人帮我挑战设计，所以我尽量用测试、契约、审计轨迹和 Release Notes 做“替代性审查”。**没有队友不是光荣，是限制；但限制也要诚实写出来。**

### 2.2 新技术与生产力工具，以及它们带来的帮助

- **AI Coding 工具**：ChatGPT、Claude Code、Codex、DeepSeek Harness，以及 VS Code / PyCharm 的 AI 插件。我主要用它们做需求拆解、代码草稿、测试补全和 bug 定位；但最终要用单测、接口契约、Git diff 和构建结果验收。它们提高了速度，但不能替我负责。
- **Python 后端**：FastAPI、SQLAlchemy、Pydantic、Celery、Redis；让我把接口、事务、状态机和异步任务拆开。
- **AI 与检索**：LangGraph、ReAct、Function Calling、RAG、BM25、Chroma；让我从“调用一个模型”走到“编排一个有工具、有状态、有约束的 Agent”。
- **前端与数据**：Vue 3、Element Plus、Pinia、Pandas；让页面能围绕真实状态呈现，而不是只放静态卡片。
- **部署与工程化**：Docker Compose、Nginx、GitHub Actions、MySQL；让项目从“本地能跑”变成“能按说明启动、能检查、能交付”。
- **AI 评测**：96 条评测、60 条独立双标、引用校验和 fallback 记录。它让我习惯用“可复现的证据”而不是“我感觉效果不错”来判断系统。

### 2.3 技术之外，这门课还带来了什么

1. **从“写功能”转向“对结果负责”**：代码能跑只是开始，业务能不能用、结论能不能复核、失败能不能降级，才是交付。
2. **学会把问题拆小、把边界写明**：大项目最容易犯的错是什么都想做；后来我习惯先问“这个阶段不做什么”。
3. **文档和测试是表达方式**：它们不是额外工作，而是让另一个“未来的自己”还能接手的接口。
4. **接受限制，不编造完成度**：没有真实用户调研、没有多人团队、没有正式答辩，这些都直接写进总结；承认边界比包装“已验证”更接近工程诚实。
5. **一人团队的自管理**：自己排期、自己切换产品/开发/测试/运维角色；最大的挑战不是技术，而是缺少第二个人说“这里不对”。

### 2.4 如果再写一段自由的话

这门课对我未来方向的影响很具体：我开始把兴趣从“写后端/调模型”转向 **AI 与业务结合**——不是做一个万能聊天框，而是把 AI 放进真实流程里，明确工具、权限、失败降级和评价标准。

如果重来一次，我会更早去做真实用户访谈和真实数据试用；也会更早组织第二个人来做代码审查。最遗憾的不是某个功能没做完，而是**一人团队缺少外部反馈**，有些判断只能自己说服自己。

给之后的学弟学妹一句话：**不要把“AI 帮我写了”当成“我完成了”；AI 负责加快草稿，人负责定义问题、验收结果和承担责任。先做能验证的东西，再谈做大的东西。**

## 三、致谢

感谢 `flowet` 老师和各位助教在课程中的组织、反馈和耐心；感谢课程中给过我交流和建议的同学。作为一个一人团队，我缺少队友的现场讨论，但课程提供的目标、节点和评审视角，让我知道“自己觉得能跑”还不够，还要能被别人检查和理解。

## 附录：项目、仓库与运行方式

### A. 最终项目与仓库

- 大作业仓库：<https://github.com/im1530/expense-audit-system>
- 作业文档仓库：<https://github.com/im1530/SoftwareEngineering>
- 最终项目说明：<https://github.com/im1530/expense-audit-system/blob/master/README.md>
- Beta 版本：<https://github.com/im1530/expense-audit-system/releases/tag/v1.1.0>
- 本次总结：<https://github.com/im1530/SoftwareEngineering/tree/main/team-project-5>

### B. 实际运行方式

本项目是**本地部署项目**，没有公网地址；按仓库说明构建和运行即可。

```bash
git clone https://github.com/im1530/expense-audit-system.git
cd expense-audit-system
docker compose up --build
```

- 访问：<http://localhost:8080>
- 初始管理员：`admin / Admin@123456`（首次登录强制改密）
- 演示账号（`testuser / manager1 / fin1` 等，密码 `Demo@123456`）需先执行：
  `docker compose exec backend python scripts/seed_demo_passwords.py`
- 不配置 `DEEPSEEK_API_KEY` 时，AI 预审会降级为规则结论，报销、审批、报表和结算仍可运行；具体手动构建与测试命令见仓库 README。

### C. 课程项目与作业总览

| 项目/作业 | 链接 |
| --- | --- |
| 第一次个人编程：论文查重 | <https://github.com/im1530/SoftwareEngineering/tree/main/3123004502> |
| 第三次作业：四则运算题目生成器 | <https://github.com/im1530/SoftwareEngineering/tree/main/arithmetic> |
| 第四次作业：费用核查智能体 | <https://github.com/im1530/SoftwareEngineering/tree/main/expense-agent> |
| 团队项目第一次作业：团队展示、选题与需求分析 | <https://github.com/im1530/SoftwareEngineering/tree/main/team-project-1> |
| 第二次团队作业：原型设计与概要设计 | <https://github.com/im1530/SoftwareEngineering/tree/main/team-project-2> |
| 团队第三次作业：Alpha 冲刺 | <https://github.com/im1530/SoftwareEngineering/tree/main/team-project-3> |
| 团队第四次作业：Beta 冲刺 | <https://github.com/im1530/SoftwareEngineering/tree/main/team-project-4> |
| 最终项目：expense-audit-system | <https://github.com/im1530/expense-audit-system> |

### D. 项目截图

![系统总体架构](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-5/assets/architecture.png)

![审核证据包](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-5/assets/evidence-pack.png)

![自动化单元测试](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-5/assets/unit-tests.png)

![AI 预审工作流轨迹](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-5/assets/ai-trace.png)

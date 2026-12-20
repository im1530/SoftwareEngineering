# 智审报销-beta冲刺

| 这个作业要求在哪里 | [作业要求](https://edu.cnblogs.com/campus/gdgy/Class56-Grade2024-CS/homework/16789) |
| --- | --- |
| 团队名称 | 智审报销 |
| 团队成员-学号 | 叶彦均-3123004502 |
| 这个作业属于哪个课程 | [班级链接](https://edu.cnblogs.com/campus/gdgy/Class56-Grade2024-CS) |
| 这个作业的目标 | 通过 Beta 冲刺继续完善项目，围绕 Alpha 遗留问题做可验证改进，并用特色功能、自动化测试和协作记录完成最终交付 |

## 一、Beta 冲刺概况

- Beta 冲刺时间：2026-12-07 ~ 2026-12-20，共 14 天；团队：智审报销（一人团队）。
- 大作业仓库：<https://github.com/im1530/expense-audit-system>
- Beta 交付版本：`v1.1.0`，Release：<https://github.com/im1530/expense-audit-system/releases/tag/v1.1.0>
- Beta 代码提交：`679c421 feat: 增加审核证据包导出并补 Beta 回归`
- 本次交付重点：新增「审核证据包」、修复详情页预审触发问题、补 5 个自动化测试、同步文档并发布 `v1.1.0`。

## 二、Alpha 冲刺后仍存在的问题、探索思路与解决过程

| Alpha 后的问题 | 探索思路 | 这次怎么解决/处理 | 结果 |
| --- | --- | --- | --- |
| 审核证据分散在规则、AI 日志、工作流、审批、结算、凭证等表/页面，审批或审计需要逐页翻 | 把证据链做成可下载的只读产物；先汇总多表，再按“最小必要”裁剪敏感字段 | 新增 `evidence_service.py` 与证据包接口，支持 Markdown/JSON；前端详情页增加「导出审核证据」按钮 | **已解决**：输出单据摘要、明细、规则、AI 结论/引用、工作流、ReAct、审批、结算、凭证；不导出 `raw_response`、票据原图和手机号/邮箱；5 个用例通过 |
| 详情页“立即预审/重新预审”调用的 `onTriggerReview` 被一段注释误包住，按钮实际上没有函数可调 | 通过前端构建与功能联调定位；核对模板引用与 script 定义 | 把注释补成正常 JSDoc，恢复 `onTriggerReview`；重新执行 `npm run build` | **已解决**：前端构建通过；详情页可正常触发预审/查看轨迹 |
| 文档里的接口数、测试数不一致（曾出现 79/80、507 等口径） | 用 OpenAPI 实际操作数和全量测试输出重新核对；统一 README/后端/前端/上线检查 | 统计出 **81 个 REST 操作**、**512 个后端单测**；同步 `README`、`backend/README`、`frontend/README`、`docs/GO_LIVE_CHECKLIST` | **已解决**：文档与本次实测一致 |
| 没有真实企业用户访谈，也没有企业真实报销数据 | 计划准备访谈提纲/试用任务，把“自建评测”和“真实使用”分开；不用主观描述代替数据 | 本次没有伪造用户/数据；在文档和本博客继续明确边界；后续补访谈与试用 | **未解决/保留边界**：自建评测+演示库仍不能替代真实企业反馈 |
| 单 worker 下 Chroma 本地持久化与 LangGraph checkpoint 的并发边界 | 评估“多进程共享 Chroma/checkpoint”的锁机制，或把检索/编排拆成独立服务 | 本轮不做多 worker；在部署文档保留边界说明，后续优先做分布式锁/独立服务化 | **未解决/后续**：不影响当前单 worker 验收，但限制吞吐 |
| AI 输出存在波动，不能承诺 100% 自动判断 | 规则优先、引用校验、失败降级、评测复跑；证据包把 AI 结论的来源和引用一并展示 | 机制继续保留；证据包让审批人能看到“规则命中+AI 引用+工作流+审批”证据；不把 AI 建议写成最终结论 | **部分缓解**：可审计性增强；波动仍存在，人做最终决定 |

## 三、Beta 冲刺的主要改进

### 3.1 新增：审核证据包

- 后端入口：`GET /api/v1/agent/review/{expense_id}/evidence-pack?format=md|json`。
- 新增服务：`backend/app/services/evidence_service.py`。
- 前端：报销详情页增加「导出审核证据」按钮，调用 `frontend/src/api/agent.ts` 下载 Markdown。
- 权限：与 AI 预审轨迹一致（本人/有审批资格的人/有 `view_all` 权限的人）；无权限 403，单据不存在 404。
- 只读：不触发模型、不修改单据状态。
- 数据最小化：不导出模型 `raw_response`、票据原图、手机号/邮箱。
- 文档：`docs/EVIDENCE_PACK.md`；README 增加功能说明和截图。
- 测试：`backend/tests/test_evidence_pack.py` 新增 5 个用例。

### 3.2 修复：详情页预审触发函数

联调时发现 `onTriggerReview` 被一段多行注释误包住，页面上“重新预审”按钮虽然存在但函数不可用。已补全 JSDoc 注释，恢复函数定义；`npm run build` 通过。

### 3.3 文档与质量口径同步

- 后端 512 个离线单测（按 `unittest discover -s tests` 实测）。
- 前端 30 个 Vitest/jsdom 用例，构建通过。
- 81 个 REST 操作（按 OpenAPI operations 统计）。
- 更新 README、backend/README、frontend/README、docs/GO_LIVE_CHECKLIST 等文档。

## 四、项目特色功能与截图

### 4.1 规则优先、引用可查、失败降级

- 规则命中优先于模型结论，命中 `block` 时不能被模型降级；
- 制度引用只能是本轮检索到的连续原文；
- 模型超时/JSON 非法/预算不足/工作流异常时降级为规则结论，并记录来源与轨迹；
- 最终审批/付款由人决定。

![AI 预审工作流轨迹](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-4/assets/ai-trace.png)

### 4.2 ReAct 只读核查

- 5 个只读工具；最多 4 步；服务端闭包绑定 `expense_id`；限流/预算/审计；
- Agent 只给报告和工具轨迹，不改单据状态、不写审批结论。

![报销详情与 AI 风险](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-4/assets/expense-detail.png)

### 4.3 审核证据包（Beta 新增）

一份可归档的审核证据文件：单据摘要、明细、规则命中、AI 结论/引用、工作流、ReAct 核查、审批、结算、凭证识别。下面是本地演示库单据 `EXP2026102915273515EB9B` 的导出截图（演示数据，不含真实敏感个人信息）。

![审核证据包](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-4/assets/evidence-pack.png)

完整示例：[evidence-pack.md](https://github.com/im1530/SoftwareEngineering/blob/main/team-project-4/assets/evidence-pack.md)

### 4.4 总体使用流程

员工建单/上传票据 → 提交送审 → 规则检查 + AI 预审（失败降级）→ 审批人审核 → 财务登记 → 提交人确认领取 → 审批/财务/审计导出审核证据包。

## 五、关键模块自动化单元测试

新增 `backend/tests/test_evidence_pack.py`，覆盖：

1. 规则命中、审批、结算进入证据包；
2. Markdown 导出；
3. JSON 导出包含 AI 引用/工作流且不含 `raw_response`；
4. 本人/本部门经理/财务/admin 可读，其他部门经理 403；
5. 单据不存在 404。

本地实测：

- `python -m unittest tests.test_evidence_pack -v`：5 个用例通过；
- `python -m unittest discover -s tests`：**Ran 512 tests, OK**；
- `npm test`：**30 passed**（4 个测试文件）；
- `npm run build`：通过。

![自动化单元测试](https://raw.githubusercontent.com/im1530/SoftwareEngineering/main/team-project-4/assets/unit-tests.png)

## 六、团队协作记录与成员 Beta 冲刺体会

### 6.1 团队协作记录

本次仍为一人团队，不虚构多人合照、视频或第二成员贡献。Beta 冲刺的协作过程以 GitHub 提交、测试输出和 Release 为准：

| 时间/阶段 | 工作 | 证据 |
| --- | --- | --- |
| Beta 冲刺期间 | 复盘 Alpha 遗留问题；设计审核证据包（数据范围、权限、敏感字段边界） | 设计/文档、`docs/EVIDENCE_PACK.md` |
| 2026-12-20 | 实现证据包服务/接口与前端按钮；修复预审触发函数注释；补 5 个测试；构建前端；同步文档 | 提交 `679c421`；后端 512 单测；前端 30 单测；`npm run build` |
| 2026-12-20 | 发布 Beta 版本 | Release `v1.1.0`：<https://github.com/im1530/expense-audit-system/releases/tag/v1.1.0> |

### 6.2 每位成员的 Beta 冲刺体会与收获

**叶彦均-3123004502：**

这次 Beta 冲刺让我意识到，项目“能跑”之后，真正决定它能不能被信任的，是证据能不能被拿出来、被复核、被传递。审核证据包看起来只是一个导出功能，实际做的时候要考虑很多边界：哪些数据可以给审批人看？要不要包含模型原始返回？权限怎么和 AI 轨迹保持一致？Markdown 里怎么避免把证据写成“AI 说它有问题”？把这些边界写进服务、接口、测试和文档，比多做一个页面更难，也更有价值。

第二个收获是做 Beta 时要主动回头找 Alpha 的问题，而不是只加新东西。比如详情页的 `onTriggerReview` 被注释块误包住，是在接入证据包、检查前端构建时发现的；如果只看接口测试，很可能漏掉这种“按钮在、函数不在”的问题。把前后端构建、全量测试、接口数、文档口径一起核对，才知道交付是否真的闭环。

仍然没解决的是真实企业访谈和真实数据、单 worker 并发，以及 AI 结果波动。Beta 不能靠一句“后续优化”掩盖这些边界；我把它们写进问题表，明确哪些已解决、哪些是后续工作。一人团队最大的限制是缺少第二个人挑战设计，所以我会继续用测试、接口契约、Release Notes 和文档把判断依据留下来，而不是只凭印象说“已经完成”。

## 七、GitHub 仓库与链接

- 大作业仓库：<https://github.com/im1530/expense-audit-system>
- Beta Release：<https://github.com/im1530/expense-audit-system/releases/tag/v1.1.0>
- 本次代码提交：<https://github.com/im1530/expense-audit-system/commit/679c421>
- 审核证据包文档：<https://github.com/im1530/expense-audit-system/blob/master/docs/EVIDENCE_PACK.md>
- 作业文档仓库：<https://github.com/im1530/SoftwareEngineering>
- 本次博客：<https://github.com/im1530/SoftwareEngineering/tree/main/team-project-4>

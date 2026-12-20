"""生成第二次团队作业的系统设计说明书和数据库设计说明书 DOCX。"""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Mm, Pt, RGBColor

PROJECT = Path(__file__).resolve().parents[1]
ASSETS = PROJECT / "assets"
DOCS = PROJECT / "docs"
FONT = "Microsoft YaHei"
NAVY = "0E2A47"


def set_run(run, *, size: float = 10.5, bold: bool = False, color: str | None = None) -> None:
    """设置文字字体（含中文 eastAsia）。"""
    run.font.name = FONT
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), FONT)  # pylint: disable=protected-access
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def set_cell(cell, text: str, *, bold: bool = False, size: float = 8.5, color: str | None = None) -> None:
    """写入表格单元格。"""
    cell.text = str(text)
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            set_run(run, size=size, bold=bold, color=color)


def shade(cell, fill: str) -> None:
    """设置单元格底色。"""
    tc_properties = cell._tc.get_or_add_tcPr()  # pylint: disable=protected-access
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_properties.append(shd)


def new_document(title: str, subtitle: str) -> Document:
    """创建 A4 文档并设置基础样式。"""
    document = Document()
    section = document.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.top_margin = Mm(20)
    section.bottom_margin = Mm(18)
    section.left_margin = Mm(20)
    section.right_margin = Mm(18)

    styles = document.styles
    normal = styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    for style_name, size in (("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11.5)):
        style = styles[style_name]
        style.font.name = FONT
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(NAVY)
        style.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run(f"智审报销 · {title}")
    set_run(run, size=8, color="6B8194")

    logo = ASSETS / "project-logo.png"
    if logo.exists():
        document.add_picture(str(logo), width=Inches(1.05))
        document.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_paragraph = document.add_paragraph()
    title_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title_paragraph.add_run(title)
    set_run(run, size=24, bold=True, color=NAVY)
    subtitle_paragraph = document.add_paragraph()
    subtitle_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle_paragraph.add_run(subtitle)
    set_run(run, size=16, color="2C6C8A")
    line = document.add_paragraph()
    line.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = line.add_run("智审报销 · AI Agent 财务报销审核系统")
    set_run(run, size=12, color="4A6477")
    document.add_paragraph()
    info = [
        ("团队名称", "智审报销（一人团队）"),
        ("团队成员", "3123004502-叶彦均"),
        ("文档版本", "V1.0"),
        ("编写日期", "2026-12-20"),
        ("参考标准", "GB/T 8567-2006《计算机软件文档编制规范》"),
    ]
    table = document.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for key, value in info:
        row = table.add_row().cells
        set_cell(row[0], key, bold=True)
        set_cell(row[1], value)
    document.add_page_break()
    return document


def add_table(document: Document, headers: list[str], rows: list[list[str]], widths: list[float] | None = None) -> None:
    """添加表格。"""
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    header_cells = table.rows[0].cells
    for index, header in enumerate(headers):
        set_cell(header_cells[index], header, bold=True, color=NAVY)
        shade(header_cells[index], "EAF4FB")
    for row_values in rows:
        row_cells = table.add_row().cells
        for index, value in enumerate(row_values):
            set_cell(row_cells[index], value)
    if widths:
        for row in table.rows:
            for index, width in enumerate(widths):
                row.cells[index].width = Mm(width)
    document.add_paragraph()


def add_image(document: Document, filename: str, caption: str, width: float = 6.2) -> None:
    """添加图片和题注。"""
    path = ASSETS / filename
    if not path.exists():
        return
    document.add_picture(str(path), width=Inches(width))
    document.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(caption)
    set_run(run, size=8.5, color="6B8194")


def add_bullets(document: Document, items: list[str]) -> None:
    """添加项目符号。"""
    for item in items:
        paragraph = document.add_paragraph(style="List Bullet")
        run = paragraph.add_run(item)
        set_run(run)


def add_terms(document: Document) -> None:
    """添加术语表。"""
    document.add_heading("1.3 术语和缩写", level=2)
    add_table(
        document,
        ["缩写", "全称/含义"],
        [
            ["AI", "Artificial Intelligence，人工智能"],
            ["LLM", "Large Language Model，大语言模型"],
            ["RAG", "Retrieval-Augmented Generation，检索增强生成"],
            ["ReAct", "Reasoning + Acting，推理与工具调用交替的 Agent 范式"],
            ["Agent", "能理解目标、调用工具并执行任务的智能体"],
            ["MCP", "Model Context Protocol，模型上下文协议"],
            ["JWT", "JSON Web Token，身份令牌"],
            ["OCR", "Optical Character Recognition，光学字符识别"],
            ["Celery", "Python 异步任务队列"],
            ["Chroma", "本地向量数据库"],
            ["BM25", "一种经典的词法检索排序算法"],
            ["ONNX", "Open Neural Network Exchange，模型交换格式"],
            ["REST", "Representational State Transfer，HTTP 接口风格"],
            ["ER", "Entity-Relationship，实体关系模型"],
            ["UML", "Unified Modeling Language，统一建模语言"],
        ],
        [35, 130],
    )


def add_system_design() -> Path:
    """生成系统设计说明书。"""
    document = new_document("系统设计说明书", "AI Agent 财务报销审核系统")
    document.add_heading("1 引言", level=1)
    document.add_heading("1.1 编写目的", level=2)
    paragraph = document.add_paragraph()
    run = paragraph.add_run(
        "本文档描述智审报销（AI Agent 财务报销审核系统）的系统设计，作为需求分析之后、编码实现和最终验收之间的设计基线。"
        "文档基于已完成的 expense-audit-system 版本整理，重点说明系统分层、模块职责、关键流程、接口、安全与可靠性设计。"
    )
    set_run(run)
    document.add_heading("1.2 项目背景", level=2)
    paragraph = document.add_paragraph()
    run = paragraph.add_run(
        "企业内部报销存在制度记不住、票据核不完、结论说不清的问题。系统采用“规则优先 + 制度 RAG + LLM 预审 + ReAct 只读核查 Agent”的组合："
        "确定性规则守住底线，制度检索给出可核对依据，模型只补充规则覆盖不到的疑点，最终审批由人决定。"
    )
    set_run(run)
    document.add_heading("1.3 术语和缩写", level=2)
    add_table(
        document,
        ["缩写", "全称/含义"],
        [
            ["AI", "Artificial Intelligence，人工智能"],
            ["LLM", "Large Language Model，大语言模型"],
            ["RAG", "Retrieval-Augmented Generation，检索增强生成"],
            ["ReAct", "Reasoning + Acting，推理与工具调用交替的 Agent 范式"],
            ["Agent", "能理解目标、调用工具并执行任务的智能体"],
            ["MCP", "Model Context Protocol，模型上下文协议"],
            ["JWT", "JSON Web Token，身份令牌"],
            ["OCR", "Optical Character Recognition，光学字符识别"],
            ["Celery", "Python 异步任务队列"],
            ["Chroma", "本地向量数据库"],
            ["BM25", "经典词法检索排序算法"],
            ["ONNX", "Open Neural Network Exchange，模型交换格式"],
            ["REST", "Representational State Transfer，HTTP 接口风格"],
            ["ER", "Entity-Relationship，实体关系模型"],
            ["UML", "Unified Modeling Language，统一建模语言"],
        ],
        [35, 130],
    )
    document.add_heading("1.4 参考资料", level=2)
    add_bullets(
        document,
        [
            "GB/T 8567-2006《计算机软件文档编制规范》",
            "GB/T 9385-2008《计算机软件需求规格说明规范》",
            "本项目《需求分析》和《数据库设计说明书》",
            "expense-audit-system 仓库 README、backend/frontend README 与制度文件",
        ],
    )
    document.add_heading("2 系统概述", level=1)
    document.add_heading("2.1 目标与定位", level=2)
    paragraph = document.add_paragraph()
    run = paragraph.add_run(
        "系统定位为企业内部报销的审核辅助平台：覆盖报销单全生命周期、审批、规则检查、制度检索、AI 预审、凭证识别、ReAct 核查、两阶段结算、报表和管理端。"
        "系统不替代会计总账、税务申报、银行付款等外部系统；AI 不输出最终审批决定。"
    )
    set_run(run)
    document.add_heading("2.2 用户角色", level=2)
    add_table(
        document,
        ["角色", "职责/权限"],
        [
            ["employee", "建单、改草稿、上传、提交/撤回/重提、登记领取、查看自己的单据"],
            ["manager", "部门审批/驳回、待办/已办、查看 AI 结论"],
            ["finance", "财务审批/驳回、待支付、登记结算、报表、凭证识别"],
            ["boss", "重大金额终审、查看风险与审批轨迹"],
            ["admin", "用户、部门、规则、审批流管理；不进审批"],
            ["finance_other", "指定审批链中的其他财务角色"],
        ],
        [35, 130],
    )
    document.add_heading("2.3 设计原则", level=2)
    add_bullets(
        document,
        [
            "规则优先：规则的确定性结论优先于模型，block 命中后最终等级不得被模型降级。",
            "引用可查：模型只能引用本轮检索到的条款，quote 必须是原文连续片段。",
            "失败降级：LLM 超时、JSON 非法、预算不足、工作流异常时降级为规则结论，不阻断业务。",
            "人机边界：AI 给建议和风险等级，最终通过/驳回/付款由人决定。",
            "分层解耦：API 只做参数/权限，业务在 service，规则/检索/模型在独立模块。",
            "最小权限与审计：按角色/部门授权，关键动作和 AI 调用留痕。",
        ],
    )
    document.add_heading("3 总体设计", level=1)
    document.add_heading("3.1 分层架构", level=2)
    add_image(document, "architecture.png", "图 3-1 系统总体架构（用户层 → 前端层 → 接入层 → 应用与智能层 → 数据与基础设施层）")
    paragraph = document.add_paragraph()
    run = paragraph.add_run(
        "系统分为用户层、前端层、接入层、应用与智能层、数据与基础设施层。前端通过 Nginx 访问 FastAPI；"
        "FastAPI 负责鉴权、路由和契约校验；service 层编排规则、制度检索、AI 工作流、凭证识别、结算和报表；"
        "Celery 执行异步预审；数据层使用 MySQL/Redis/Chroma/文件存储，模型层使用 DeepSeek。"
    )
    set_run(run)
    document.add_heading("3.2 技术栈", level=2)
    add_table(
        document,
        ["层次", "技术", "用途"],
        [
            ["前端", "Vue 3.5、Element Plus 2.8、Pinia 2.2、Vue Router 4.4、Vite 5.4", "管理端/用户端页面、状态与路由"],
            ["后端", "Python 3.13、FastAPI、SQLAlchemy、Pydantic", "REST API、业务服务、契约校验"],
            ["数据", "MySQL 5.7+、Redis", "业务数据、限流/缓存"],
            ["检索", "Chroma + ONNX embedding、BM25", "制度条款检索与混合检索"],
            ["AI", "DeepSeek（OpenAI 兼容）、LangGraph", "预审工作流、ReAct 核查 Agent"],
            ["异步", "Celery", "AI 预审异步任务与重试"],
            ["部署", "Docker Compose、Nginx、systemd", "本地/内网部署与反代"],
        ],
        [25, 90, 50],
    )
    document.add_heading("3.3 运行环境与部署", level=2)
    add_table(
        document,
        ["项", "要求"],
        [
            ["后端", "Python 3.13；FastAPI；单 worker（Chroma 本地持久化与 LangGraph checkpoint 边界）"],
            ["数据库", "MySQL 5.7+；Redis"],
            ["前端", "Node 18+；Vite 构建；Nginx 托管静态资源并反代 /api"],
            ["AI", "DEEPSEEK_API_KEY 可选；不配置时 AI 预审自动降级，不影响报销/审批"],
            ["部署", "Docker Compose 一键体验；Nginx/systemd 样例；健康检查 /health"],
        ],
        [30, 135],
    )
    document.add_heading("4 模块设计", level=1)
    document.add_heading("4.1 前端模块", level=2)
    add_table(
        document,
        ["页面/模块", "职责", "权限"],
        [
            ["Login", "登录、首登强制改密、AI 授权", "公开"],
            ["Dashboard", "统计卡片、最近单据、AI 授权", "登录"],
            ["ExpenseList", "我的报销、筛选/分页、提交/撤回/撤销", "employee"],
            ["ExpenseSubmit", "多明细表单、附件上传、规则预检", "employee"],
            ["ExpenseDetail", "明细、发票、AI 结论、审批轨迹、支付/结算", "有权限用户"],
            ["ApprovalCenter", "待办/已办、通过/驳回", "manager/finance/boss"],
            ["Reports", "总览/按月/部门/类别、导出", "finance/boss/admin"],
            ["TraceView", "工作流节点、耗时、token、引用、凭证结论", "有权限用户"],
            ["Settlement", "财务待支付、登记结算、提交人确认领取", "finance/提交人"],
            ["admin/UserManage、DepartmentManage、RuleManage、FlowManage", "用户/部门/规则/审批流 CRUD", "admin"],
        ],
        [45, 90, 35],
    )
    document.add_heading("4.2 后端 API 模块", level=2)
    add_table(
        document,
        ["模块", "职责"],
        [
            ["api/v1/auth", "注册/登录/改密/AI 数据授权/当前用户"],
            ["api/v1/expense", "草稿、三级列表、明细、状态流转、轨迹"],
            ["api/v1/approval", "审批执行、我的待办/已办、流程状态"],
            ["api/v1/attachment", "上传、列表、签名下载、凭证识别、软删"],
            ["api/v1/report", "总览/按月/部门/类别统计、xlsx 导出"],
            ["api/v1/agent", "AI 预审触发/查询/工作流轨迹；核查 Agent 接口"],
            ["api/v1/admin/*", "用户、部门、规则、审批流管理"],
        ],
        [45, 120],
    )
    document.add_heading("4.3 核心服务/智能模块", level=2)
    add_table(
        document,
        ["模块", "设计要点"],
        [
            ["规则引擎", "类别限额、缺票、重复、跨期四类；命中即生成证据；block 优先"],
            ["制度 RAG", "33 条条款；BM25/Chroma；按类型/角色/金额过滤；引用校验"],
            ["AI 预审", "LangGraph 六节点：load → document → rule → rag → risk → decision"],
            ["ReAct 核查 Agent", "5 个只读工具；最多 4 步；服务端绑定 expense_id；报告+轨迹"],
            ["凭证识别", "上传图片/PDF 预处理、OCR/多模态识别、金额/日期/发票号比对"],
            ["两阶段结算", "财务登记 → 提交人确认领取；站内通知"],
            ["审计/运维", "workflow run/step、AI 日志、迁移、备份、保留期、告警"],
        ],
        [40, 120],
    )
    document.add_heading("4.4 AI 预审工作流", level=2)
    paragraph = document.add_paragraph()
    run = paragraph.add_run(
        "预审由 Celery 异步触发：load 加载单据上下文；document 解析凭证；rule 运行四类规则；rag 检索制度；"
        "risk 调用 LLM 生成风险与引用；decision 生成确定性结论。任何节点异常都记录 failed 并进入降级路径。"
    )
    set_run(run)
    add_bullets(
        document,
        [
            "AI 输入前做脱敏、控制字符清洗、截断和边界防护。",
            "模型输出经过 Pydantic Schema、引用校验和规则优先级守卫。",
            "任务支持幂等、原子领取、重试、失败落库、僵尸 run 收尾。",
            "每日 token/费用预算；AI 调用有超时与限流。",
        ],
    )
    document.add_heading("4.5 ReAct 核查 Agent", level=2)
    add_table(
        document,
        ["只读工具", "返回"],
        [
            ["get_expense_overview", "单据概览、明细、规则命中"],
            ["search_policy", "制度条款与检索分数"],
            ["find_similar_expenses", "同人/同日/同类/同额历史明细"],
            ["get_approval_trail", "审批层级、状态、意见"],
            ["check_invoice_duplicate", "同提交人的发票号重复"],
        ],
        [55, 110],
    )
    paragraph = document.add_paragraph()
    run = paragraph.add_run(
        "Agent 使用 LangGraph ReAct，最多 4 步工具调用；工具只读，expense_id 在服务端闭包绑定，避免模型越权；"
        "报告和工具轨迹独立落库，不修改单据状态。"
    )
    set_run(run)
    document.add_heading("5 接口设计", level=1)
    document.add_heading("5.1 REST 约定", level=2)
    add_bullets(
        document,
        [
            "基础路径 /api/v1；JSON 请求/响应；JWT 放在 Authorization: Bearer。",
            "错误结构 code/message/request_id；401/403/404/409/422/429 有明确语义。",
            "分页使用 page/page_size；金额使用 Decimal 字符串，避免浮点误差。",
            "登录/上传/AI 触发有独立限流；429 返回 Retry-After。",
        ],
    )
    document.add_heading("5.2 主要接口域", level=2)
    add_table(
        document,
        ["接口域", "代表接口"],
        [
            ["认证", "/auth/login、/auth/me、/auth/change-password、/auth/ai-consent"],
            ["报销", "/expense、/expense/{id}、/expense/{id}/submit、撤回/重提/轨迹"],
            ["审批", "/approval/todo、/approval/done、/approval/{expense_id}"],
            ["附件", "/attachments、/attachments/{id}/download、/attachments/{id}/extract"],
            ["AI", "/expense/{id}/ai-review、/expense/{id}/investigate、/workflow/trace"],
            ["报表", "/reports/overview、/reports/monthly、/reports/department、/reports/category"],
            ["管理端", "/admin/users、/admin/departments、/admin/rules、/admin/flows"],
        ],
        [30, 135],
    )
    document.add_heading("5.3 外部接口", level=2)
    add_table(
        document,
        ["外部系统", "协议/用途"],
        [
            ["DeepSeek", "OpenAI 兼容 Chat Completions；tool calling；超时/预算/重试控制"],
            ["Chroma/ONNX", "本地向量检索；无外部网络依赖"],
            ["MySQL", "业务、审批、AI 审计、工作流检查点"],
            ["Redis", "限流、缓存、Celery broker"],
            ["文件存储", "附件按年月分目录；签名 URL 下载"],
        ],
        [35, 130],
    )
    document.add_heading("6 关键流程设计", level=1)
    document.add_heading("6.1 用例图", level=2)
    add_image(document, "use-case.png", "图 6-1 系统用例图")
    document.add_heading("6.2 活动图", level=2)
    add_image(document, "activity.png", "图 6-2 报销与 AI 预审活动图", width=4.6)
    document.add_heading("6.3 类图", level=2)
    add_image(document, "class-diagram.png", "图 6-3 核心领域类图（简化）")
    document.add_heading("6.4 时序图", level=2)
    add_image(document, "sequence-ai-review.png", "图 6-4 AI 预审工作流时序图")
    document.add_heading("6.5 协作图", level=2)
    add_image(document, "collaboration-ai-review.png", "图 6-5 AI 预审对象协作图")
    document.add_heading("7 数据设计", level=2)
    paragraph = document.add_paragraph()
    run = paragraph.add_run(
        "数据库的详细设计见《智审报销_数据库设计说明书》。核心实体包括用户、部门、报销单、明细、类别、审批流、审批记录、规则、规则命中、AI 预审日志、凭证识别、Agent 核查、工作流、附件、结算和通知。"
        "关系数据库使用 MySQL；Chroma/Redis 分别承担向量检索和缓存/限流，不属于关系模式。"
    )
    set_run(run)
    document.add_heading("8 安全设计", level=1)
    add_bullets(
        document,
        [
            "JWT + 角色/部门/流程权限；管理端仅 admin；AI 影像识别需要用户授权。",
            "附件使用签名 URL，不暴露磁盘路径；文件按年月分目录。",
            "AI 输入做脱敏/截断；工具只读且服务端绑定 expense_id，防止跨单据读取。",
            "AI 调用有每日 token/费用预算、限流、超时和失败降级。",
            "关键操作、AI 调用、工作流节点、规则命中、审批记录留审计；数据库备份和保留期脚本。",
        ],
    )
    document.add_heading("9 可靠性与性能设计", level=1)
    add_bullets(
        document,
        [
            "AI 失败/超时/JSON 非法/预算不足/工作流异常自动规则兜底，标记 is_fallback。",
            "预审任务支持幂等、原子领取、重试、失败落库、僵尸 run 收尾。",
            "规则命中 block 不可被模型降级；引用只接受本轮检索到的连续原文。",
            "单 worker：Chroma 本地持久化和 LangGraph MySQL checkpoint 的边界已在部署文档说明。",
            "AI 调用和任务异步化；登录/上传/AI 触发独立限流；每日预算控制成本。",
        ],
    )
    document.add_heading("10 测试与验收", level=1)
    add_table(
        document,
        ["类别", "指标/证据"],
        [
            ["后端", "507 个离线单测；约 80 个 REST 接口；11 个迁移"],
            ["前端", "13 个页面（含 4 个管理端）；30 个单测"],
            ["评测", "96 条标注案例；68 条要求引用；制度检索核心条款覆盖 100%"],
            ["评测", "剔除 4 条 ai_fallback 后决策一致率/风险等级 100%，高危漏放 0"],
            ["评测", "60 条独立双标：58/60 一致，κ=0.9495（95%CI 0.8705–1.0000）"],
            ["部署", "Docker Compose、Nginx/systemd、健康检查；CI"],
        ],
        [30, 135],
    )
    document.add_heading("11 风险与后续", level=1)
    add_bullets(
        document,
        [
            "缺少一线用户访谈和真实企业数据；后续补充访谈、试用和更大标注集。",
            "LLM 结果有波动；持续用引用校验、规则优先和失败降级控制。",
            "单 worker 限制；后续为 Chroma/checkpoint 做分布式锁或独立服务化。",
            "MCP/语音/移动端是后续加分项；不在本期承诺。",
        ],
    )
    DOCS.mkdir(parents=True, exist_ok=True)
    path = DOCS / "智审报销_系统设计说明书.docx"
    document.save(path)
    return path


def add_db_table_list(document: Document) -> None:
    """添加 21 张表的逻辑模型。"""
    rows = [
        ["approval_flows", "审批流模板：名称、层级 JSON、是否默认、启停", "id / name / levels / is_default"],
        ["approvals", "单据审批记录：审批人、层级、状态、意见", "id / expense_id / approver_id / flow_id"],
        ["attachments", "附件元数据：路径、MIME、大小、上传人、软删", "id / expense_item_id / uploaded_by"],
        ["expense_rule_hits", "规则命中快照：规则、级别、消息、证据 JSON", "id / expense_id / rule_id"],
        ["categories", "费用类别与单次限额", "id / code / max_amount / expense_type"],
        ["departments", "部门与负责人", "id / name / manager_id"],
        ["expense_items", "报销明细：类别、金额、日期、发票号", "id / expense_id / category_id"],
        ["expenses", "报销主单：单号、提交人、金额、状态、流程", "id / expense_no / user_id / flow_id"],
        ["rules", "规则定义：类型、条件、动作、级别、JSON 配置", "id / rule_type / action / severity"],
        ["users", "用户、角色、部门、登录/授权字段", "id / username / email / role / department_id"],
        ["ai_review_logs", "AI 预审审计：模型、Prompt、token、费用、降级", "id / expense_id / risk_level"],
        ["document_extractions", "凭证识别记录：类型、金额、日期、票号", "id / attachment_id / expense_item_id"],
        ["workflow_runs", "预审工作流 run：状态、节点、决策、token/费用", "id / expense_id / review_log_id"],
        ["workflow_steps", "工作流节点级审计：节点、耗时、错误", "id / run_id / node / status"],
        ["workflow_checkpoints", "LangGraph checkpoint 主体", "thread_id / checkpoint_ns / checkpoint_id"],
        ["workflow_checkpoint_blobs", "LangGraph channel 值", "thread_id / channel / version"],
        ["workflow_checkpoint_writes", "LangGraph pending writes", "thread_id / checkpoint_id / task_id"],
        ["maintenance_runs", "运维任务审计", "id / job / status / started_at"],
        ["expense_settlements", "两阶段结算记录：登记/领取、操作人、渠道", "id / expense_id / action"],
        ["notifications", "站内通知", "id / user_id / type / is_read"],
        ["agent_investigations", "ReAct 核查记录：问题、报告、轨迹、token", "id / expense_id / status"],
    ]
    add_table(
        document,
        ["表名", "用途", "主键/关键字段"],
        rows,
        [32, 82, 58],
    )


def add_mapping(document: Document) -> None:
    """添加对象关系映射表。"""
    rows = [
        ["User", "users", "用户账号、角色、部门、AI 授权"],
        ["Department", "departments", "部门与负责人"],
        ["Expense", "expenses", "报销主单"],
        ["ExpenseItem", "expense_items", "报销明细"],
        ["Category", "categories", "费用类别与限额"],
        ["ApprovalFlow", "approval_flows", "审批流模板"],
        ["Approval", "approvals", "审批记录"],
        ["Rule", "rules", "规则定义"],
        ["ExpenseRuleHit", "expense_rule_hits", "规则命中快照"],
        ["AiReviewLog", "ai_review_logs", "AI 预审审计"],
        ["DocumentExtraction", "document_extractions", "凭证识别记录"],
        ["Attachment", "attachments", "附件元数据"],
        ["AgentInvestigation", "agent_investigations", "ReAct 核查记录"],
        ["WorkflowRun", "workflow_runs", "预审工作流 run"],
        ["WorkflowStep", "workflow_steps", "工作流节点"],
        ["WorkflowCheckpoint", "workflow_checkpoints", "检查点主体"],
        ["WorkflowCheckpointBlob", "workflow_checkpoint_blobs", "LangGraph channel 值"],
        ["WorkflowCheckpointWrite", "workflow_checkpoint_writes", "LangGraph pending writes"],
        ["ExpenseSettlement", "expense_settlements", "结算记录"],
        ["Notification", "notifications", "站内通知"],
        ["MaintenanceRun", "maintenance_runs", "运维审计"],
    ]
    add_table(document, ["Python 模型/对象", "数据库表", "说明"], rows, [43, 57, 72])


def add_database_design() -> Path:
    """生成数据库设计说明书。"""
    document = new_document("数据库设计说明书", "AI Agent 财务报销审核系统数据库设计")
    document.add_heading("1 引言", level=1)
    document.add_heading("1.1 编写目的", level=2)
    paragraph = document.add_paragraph()
    run = paragraph.add_run(
        "本文档描述智审报销的数据库概念结构、逻辑结构、物理设计和对象关系映射，作为数据库实现、测试、备份和后续演进的依据。"
        "数据库结构以 expense-audit-system 的 schema.sql 与迁移脚本为准。"
    )
    set_run(run)
    document.add_heading("1.2 参考资料", level=2)
    add_bullets(
        document,
        [
            "GB/T 8567-2006《计算机软件文档编制规范》",
            "expense-audit-system/backend/app/sql/schema.sql",
            "expense-audit-system/backend/migrations/versions（11 个迁移）",
            "本项目《系统设计说明书》",
        ],
    )
    document.add_heading("1.3 术语和缩写", level=2)
    add_table(
        document,
        ["缩写", "含义"],
        [
            ["ER", "Entity-Relationship，实体关系模型"],
            ["PK", "Primary Key，主键"],
            ["FK", "Foreign Key，外键"],
            ["DDL", "Data Definition Language，数据定义语言"],
            ["JSON", "JavaScript Object Notation"],
            ["ORM", "Object-Relational Mapping，对象关系映射"],
            ["InnoDB", "MySQL 的事务型存储引擎"],
            ["utf8mb4", "MySQL 的 UTF-8 完整字符集"],
            ["RAG", "Retrieval-Augmented Generation，检索增强生成"],
            ["ReAct", "Reasoning + Acting 的 Agent 工作方式"],
        ],
        [30, 135],
    )
    document.add_heading("2 数据库环境", level=1)
    add_table(
        document,
        ["项", "设计"],
        [
            ["关系数据库", "MySQL 5.7+；InnoDB；utf8mb4"],
            ["缓存/队列", "Redis（限流、缓存、Celery broker）"],
            ["向量检索", "Chroma（本地持久化）与 ONNX embedding；不属于关系模式"],
            ["迁移", "backend/migrations/versions 共 11 个迁移；schema.sql 作为结构快照"],
            ["备份", "mysqldump 备份 + 恢复演练；保留期清理；maintenance_runs 审计"],
            ["运行约束", "当前单 worker；Chroma/checkpoint 的并发写边界在部署文档说明"],
        ],
        [35, 130],
    )
    document.add_heading("3 概念结构设计", level=1)
    document.add_heading("3.1 ER 图", level=2)
    add_image(document, "er-diagram.png", "图 3-1 核心数据库 ER 图（简化）")
    paragraph = document.add_paragraph()
    run = paragraph.add_run(
        "核心聚合是 Expense：Expense 关联 ExpenseItem、Approval、ExpenseRuleHit、AiReviewLog、AgentInvestigation、WorkflowRun、ExpenseSettlement 和 Notification；"
        "User 关联 Expense、Approval、Attachment、DocumentExtraction、AgentInvestigation；Category 关联 ExpenseItem；Rule 关联 ExpenseRuleHit；"
        "ApprovalFlow 关联 Approval；WorkflowRun 关联 WorkflowStep 与 AI 预审日志。"
    )
    set_run(run)
    document.add_heading("3.2 核心实体", level=2)
    add_table(
        document,
        ["实体", "说明"],
        [
            ["User", "员工/经理/财务/老板/管理员；JWT 身份与角色权限"],
            ["Department", "部门与负责人；用户归属部门"],
            ["Expense", "报销主单；金额、状态、审批链、提交/审批/支付时间"],
            ["ExpenseItem", "明细；类别、金额、日期、发票号、无票原因"],
            ["Category", "费用类别与单次限额；费用大类"],
            ["ApprovalFlow / Approval", "审批流模板与逐级审批记录"],
            ["Rule / ExpenseRuleHit", "规则定义与单据命中快照（证据、级别、条款号）"],
            ["AiReviewLog", "AI 预审审计；模型、Prompt、风险、降级、token/费用"],
            ["AgentInvestigation", "ReAct 核查记录；问题、报告、轨迹、token"],
            ["WorkflowRun / WorkflowStep", "LangGraph 预审运行与节点审计"],
            ["Attachment / DocumentExtraction", "附件元数据与凭证识别结果"],
            ["ExpenseSettlement / Notification", "两阶段结算与站内通知"],
        ],
        [45, 120],
    )
    document.add_heading("4 逻辑结构设计", level=1)
    document.add_heading("4.1 表清单（21 张）", level=2)
    add_db_table_list(document)
    document.add_heading("4.2 关系数据模型", level=2)
    add_table(
        document,
        ["关系/表", "主键", "主要外键/引用", "说明"],
        [
            ["users", "id", "department_id → departments.id", "用户名/邮箱唯一；角色枚举"],
            ["departments", "id", "manager_id → users.id", "名称唯一；负责人可空"],
            ["expenses", "id", "user_id → users.id；flow_id → approval_flows.id；department_id；registered_by", "expense_no 唯一；状态枚举"],
            ["expense_items", "id", "expense_id → expenses.id；category_id → categories.id", "金额 DECIMAL；日期/发票号"],
            ["categories", "id", "—", "code 唯一；单次限额"],
            ["approval_flows", "id", "—", "levels JSON；默认流唯一性由服务保证"],
            ["approvals", "id", "expense_id；approver_id → users.id；flow_id → approval_flows.id", "层级/状态/意见"],
            ["rules", "id", "—", "类型/动作/级别/JSON 配置"],
            ["expense_rule_hits", "id", "expense_id → expenses.id", "规则命中快照"],
            ["ai_review_logs", "id", "expense_id → expenses.id；triggered_by → users.id", "AI 审计/token/降级"],
            ["agent_investigations", "id", "expense_id → expenses.id；created_by → users.id", "报告/轨迹"],
            ["attachments", "id", "expense_item_id → expense_items.id；uploaded_by → users.id", "签名 URL/软删"],
            ["document_extractions", "id", "attachment_id；expense_item_id", "凭证识别"],
            ["workflow_runs", "id", "expense_id；review_log_id → ai_review_logs.id", "run/状态/决策"],
            ["workflow_steps", "id", "run_id → workflow_runs.id", "节点耗时/token/错误"],
            ["expense_settlements", "id", "expense_id → expenses.id", "登记/领取动作"],
            ["notifications", "id", "user_id → users.id", "站内通知"],
            ["maintenance_runs", "id", "—", "运维任务审计"],
            ["workflow_checkpoints", "thread_id, checkpoint_ns, checkpoint_id", "—", "LangGraph 检查点"],
            ["workflow_checkpoint_blobs", "thread_id, checkpoint_ns, channel, version", "—", "通道值"],
            ["workflow_checkpoint_writes", "thread_id, checkpoint_ns, checkpoint_id, task_id, idx", "—", "pending writes"],
        ],
        [38, 42, 50, 42],
    )
    document.add_heading("4.3 关键字段设计", level=2)
    add_table(
        document,
        ["表", "关键字段", "设计目的"],
        [
            ["expenses", "total_amount DECIMAL(12,2)；status ENUM；approval_chain JSON；current_level", "金额精确、状态机、审批链快照"],
            ["expense_items", "amount DECIMAL(12,2)；expense_date DATE；invoice_no；no_invoice_reason", "明细金额/日期/票号/无票说明"],
            ["approvals", "status ENUM；level；comment；acted_at", "逐级审批与审计"],
            ["expense_rule_hits", "rule_type；rule_name；clause_id；level；message；evidence JSON", "规则结论可追溯"],
            ["ai_review_logs", "model；prompt_version；policy_version；risk_score；risk_level；is_fallback；token/费用", "AI 调用可审计/降级可见"],
            ["agent_investigations", "question；report；trace JSON；latency/token；error_message", "核查 Agent 过程与结果"],
            ["workflow_runs/steps", "status；current_node；decision；node；latency_ms；summary/error", "工作流运行与节点级审计"],
            ["workflow_checkpoint*", "thread_id；checkpoint_ns；checkpoint_id；blob", "LangGraph 检查点与恢复"],
        ],
        [33, 75, 64],
    )
    document.add_heading("5 物理设计", level=1)
    add_bullets(
        document,
        [
            "存储引擎 InnoDB，字符集 utf8mb4；金额统一 DECIMAL(12,2)，避免浮点误差。",
            "状态使用 ENUM/字符串枚举；配置、审批链、证据、轨迹等使用 JSON；文本用 VARCHAR/TEXT。",
            "主键/外键/普通索引按查询路径建立；用户名、邮箱、部门名、费用类别 code、报销单号等有唯一约束。",
            "附件文件存文件系统，数据库只存元数据与相对路径；下载使用短期签名 URL。",
            "审计表保留历史快照；规则命中不建强外键，以保留历史；工作流/检查点有独立表。",
            "保留期/备份/恢复/迁移由 scripts 与 migrations 管理；运维任务写 maintenance_runs。",
        ],
    )
    document.add_heading("6 对象关系映射", level=1)
    add_mapping(document)
    document.add_heading("7 数据安全、备份与保留期", level=1)
    add_bullets(
        document,
        [
            "数据库账号最小权限；生产密钥/密码从环境变量或密钥配置读取，不进入仓库。",
            "JWT 鉴权；角色/部门/流程判断；AI 影像识别需用户授权。",
            "附件元数据与文件分离；签名 URL 有有效期；不暴露磁盘路径。",
            "备份使用 mysqldump，定期恢复演练；附件/原文/检查点按保留期清理（支持 dry-run）。",
            "审计：审批、AI 调用、工作流、规则命中、结算、通知、维护任务均有记录。",
        ],
    )
    document.add_heading("8 验收与后续", level=1)
    add_table(
        document,
        ["类别", "验收/后续"],
        [
            ["结构验收", "21 张表与 11 个迁移一致；schema.sql 可作为新环境初始化快照"],
            ["数据验收", "JSON 配置/轨迹/证据可存可查；金额/日期/状态符合业务"],
            ["测试", "507 个后端单测覆盖模型/服务/权限/契约/降级；独立测试库"],
            ["边界", "没有企业真实数据；Chroma/Redis 不在关系模式内；单 worker 约束说明"],
            ["后续", "补充真实用户数据、访谈；多 worker 分布式锁；MCP 工具化；更大标注集"],
        ],
        [30, 135],
    )
    DOCS.mkdir(parents=True, exist_ok=True)
    path = DOCS / "智审报销_数据库设计说明书.docx"
    document.save(path)
    return path


def main() -> None:
    """生成两份 DOCX 源文件。"""
    system_path = add_system_design()
    database_path = add_database_design()
    print(f"wrote {system_path}")
    print(f"wrote {database_path}")


if __name__ == "__main__":
    main()

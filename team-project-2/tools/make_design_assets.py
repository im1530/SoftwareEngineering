"""生成第二次团队作业所需的系统设计与数据库设计图。"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # pylint: disable=wrong-import-position
from matplotlib.font_manager import FontProperties  # pylint: disable=wrong-import-position
from matplotlib.patches import (  # pylint: disable=wrong-import-position
    Circle,
    Ellipse,
    FancyArrowPatch,
    FancyBboxPatch,
    Polygon,
)

ASSETS = Path(__file__).resolve().parents[1] / "assets"
FONT_REGULAR = "C:/Windows/Fonts/msyh.ttc"
FONT_BOLD = "C:/Windows/Fonts/msyhbd.ttc"
NAVY = "#0E2A47"
TEAL = "#30B6A4"
LIGHT = "#EAF4FB"
FONT = FontProperties(fname=FONT_REGULAR)
FONT_BOLD_PROP = FontProperties(fname=FONT_BOLD)


def new_figure(title: str, size: tuple[float, float] = (16.0, 10.0)):
    """创建统一风格画布。"""
    figure, axis = plt.subplots(figsize=size, dpi=150)
    figure.patch.set_facecolor("white")
    axis.set_xlim(0, 1)
    axis.set_ylim(0, 1)
    axis.axis("off")
    figure.suptitle(
        title,
        fontproperties=FONT_BOLD_PROP,
        fontsize=22,
        color=NAVY,
        y=0.97,
    )
    return figure, axis


def box(
    axis: plt.Axes,
    x: float,
    y: float,
    width: float,
    height: float,
    text: str,
    *,
    facecolor: str = LIGHT,
    edgecolor: str = "#2C6C8A",
    fontsize: float = 11,
    fontproperties: FontProperties | None = None,
    linewidth: float = 1.2,
    rounding: float = 0.02,
) -> None:
    """画一个圆角框并居中放文字。"""
    axis.add_patch(
        FancyBboxPatch(
            (x, y),
            width,
            height,
            boxstyle=f"round,pad=0.008,rounding_size={rounding}",
            facecolor=facecolor,
            edgecolor=edgecolor,
            linewidth=linewidth,
            zorder=2,
        )
    )
    axis.text(
        x + width / 2,
        y + height / 2,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
        color="#0E2A47",
        linespacing=1.45,
        fontproperties=fontproperties or FONT,
        zorder=3,
    )


def arrow(
    axis: plt.Axes,
    start: tuple[float, float],
    end: tuple[float, float],
    label: str = "",
    *,
    color: str = "#55758C",
    linestyle: str = "-",
    connectionstyle: str = "arc3,rad=0.0",
    fontsize: float = 8.5,
) -> None:
    """画一条带标签的箭头。"""
    axis.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=12,
            linewidth=1.1,
            color=color,
            linestyle=linestyle,
            connectionstyle=connectionstyle,
            zorder=1,
        )
    )
    if label:
        axis.text(
            (start[0] + end[0]) / 2,
            (start[1] + end[1]) / 2 + 0.018,
            label,
            ha="center",
            va="bottom",
            fontsize=fontsize,
            color="#3F5666",
            fontproperties=FONT,
            zorder=4,
        )


def diamond(axis: plt.Axes, x: float, y: float, text: str) -> None:
    """画一个决策菱形。"""
    half_w, half_h = 0.095, 0.052
    axis.add_patch(
        Polygon(
            [(x, y + half_h), (x + half_w, y), (x, y - half_h), (x - half_w, y)],
            closed=True,
            facecolor="#FFF3E2",
            edgecolor="#B77B31",
            linewidth=1.2,
            zorder=2,
        )
    )
    axis.text(
        x,
        y,
        text,
        ha="center",
        va="center",
        fontsize=9.5,
        color=NAVY,
        fontproperties=FONT,
        zorder=3,
    )


def make_architecture() -> None:
    """系统总体架构图。"""
    figure, axis = new_figure("智审报销 · 系统总体架构", (18, 11))
    layers = [
        (0.83, "用户层", "#E8F1FB", ["员工", "部门经理", "财务", "老板", "管理员"]),
        (0.66, "前端层", "#EAF7E8", ["Vue 3 前台", "管理端页面", "Pinia / Router", "Axios / API"]),
        (0.49, "接入层", "#F0EAFB", ["Nginx", "FastAPI Routers", "JWT / 权限", "限流 / 审计"]),
        (
            0.26,
            "应用与智能层",
            "#FFF3E2",
            [
                "报销 / 审批 / 结算",
                "规则引擎",
                "制度 RAG",
                "AI 预审 LangGraph",
                "ReAct 核查 Agent",
                "凭证识别",
                "报表 / 通知",
                "管理端服务",
            ],
        ),
        (
            0.03,
            "数据与基础设施层",
            "#FDEFF2",
            ["MySQL", "Redis", "Chroma / ONNX", "文件存储", "DeepSeek / LLM", "Celery", "备份 / 保留期"],
        ),
    ]
    for y, label, color, components in layers:
        axis.add_patch(
            FancyBboxPatch(
                (0.02, y),
                0.96,
                0.13 if label != "应用与智能层" else 0.18,
                boxstyle="round,pad=0.008,rounding_size=0.02",
                facecolor=color,
                edgecolor="#B7C7D4",
                linewidth=1,
                zorder=0,
            )
        )
        axis.text(
            0.055,
            y + (0.065 if label != "应用与智能层" else 0.09),
            label,
            ha="center",
            va="center",
            fontsize=12,
            fontweight="bold",
            color=NAVY,
            fontproperties=FONT_BOLD_PROP,
            rotation=270,
        )
        count = len(components)
        left = 0.11
        usable = 0.86
        gap = 0.02
        width = (usable - gap * (count - 1)) / count
        height = 0.085 if label != "应用与智能层" else 0.115
        for index, component in enumerate(components):
            box(
                axis,
                left + index * (width + gap),
                y + (0.022 if label != "应用与智能层" else 0.035),
                width,
                height,
                component,
                fontsize=10.5 if label != "应用与智能层" else 9.5,
            )
    for y_top, y_bottom in ((0.83, 0.66), (0.66, 0.49), (0.49, 0.26), (0.26, 0.03)):
        arrow(axis, (0.5, y_top), (0.5, y_bottom + 0.13 if y_bottom == 0.03 else y_bottom + 0.13))
    figure.text(
        0.5,
        0.008,
        "规则优先 · LLM 补位 · 引用可查 · 失败降级 · 人做决定",
        ha="center",
        fontsize=11,
        color="#4A6477",
        fontproperties=FONT,
    )
    figure.tight_layout(rect=(0, 0.02, 1, 0.95))
    figure.savefig(ASSETS / "architecture.png", bbox_inches="tight")
    plt.close(figure)


def stick_actor(axis: plt.Axes, x: float, y: float, label: str) -> None:
    """画简化人物符号。"""
    axis.add_patch(Circle((x, y + 0.055), 0.018, facecolor="white", edgecolor=NAVY, linewidth=1.2, zorder=3))
    axis.plot([x, x], [y + 0.037, y - 0.01], color=NAVY, linewidth=1.2, zorder=3)
    axis.plot([x - 0.038, x + 0.038], [y + 0.02, y + 0.02], color=NAVY, linewidth=1.2, zorder=3)
    axis.plot([x, x - 0.025], [y - 0.01, y - 0.055], color=NAVY, linewidth=1.2, zorder=3)
    axis.plot([x, x + 0.025], [y - 0.01, y - 0.055], color=NAVY, linewidth=1.2, zorder=3)
    axis.text(x, y - 0.085, label, ha="center", va="top", fontsize=11, color=NAVY, fontproperties=FONT)


def make_usecase() -> None:
    """系统用例图。"""
    figure, axis = new_figure("智审报销 · 系统用例图", (16, 10))
    axis.add_patch(
        FancyBboxPatch(
            (0.2, 0.07),
            0.62,
            0.85,
            boxstyle="round,pad=0.01,rounding_size=0.025",
            facecolor="#F7FAFC",
            edgecolor="#2C6C8A",
            linewidth=1.3,
            zorder=0,
        )
    )
    axis.text(0.51, 0.89, "智审报销", ha="center", fontsize=13, color=NAVY, fontproperties=FONT_BOLD_PROP)
    use_cases = {
        "提交/撤回报销": (0.51, 0.78),
        "审批/驳回": (0.51, 0.66),
        "查看 AI 结论/轨迹": (0.51, 0.54),
        "触发 AI 核查": (0.51, 0.42),
        "上传/识别凭证": (0.33, 0.30),
        "财务登记/结算": (0.69, 0.30),
        "查看报表": (0.51, 0.18),
        "管理用户/部门/规则/流程": (0.51, 0.05),
    }
    for label, (x, y) in use_cases.items():
        axis.add_patch(
            Ellipse(
                (x, y),
                0.24 if label != "管理用户/部门/规则/流程" else 0.30,
                0.085,
                facecolor="#E8F7F4",
                edgecolor="#2C8F83",
                linewidth=1.1,
                zorder=2,
            )
        )
        axis.text(x, y, label, ha="center", va="center", fontsize=10.5, color=NAVY, fontproperties=FONT)
    actors = {
        "员工": (0.08, 0.78),
        "部门经理": (0.08, 0.54),
        "财务": (0.08, 0.30),
        "老板": (0.92, 0.66),
        "管理员": (0.92, 0.22),
    }
    for label, (x, y) in actors.items():
        stick_actor(axis, x, y, label)
    links = [
        ((0.115, 0.78), (0.39, 0.78)),
        ((0.115, 0.78), (0.33, 0.30)),
        ((0.115, 0.78), (0.39, 0.54)),
        ((0.115, 0.54), (0.39, 0.66)),
        ((0.115, 0.54), (0.39, 0.54)),
        ((0.115, 0.54), (0.39, 0.42)),
        ((0.115, 0.30), (0.39, 0.66)),
        ((0.115, 0.30), (0.58, 0.30)),
        ((0.115, 0.30), (0.39, 0.54)),
        ((0.115, 0.30), (0.39, 0.42)),
        ((0.115, 0.30), (0.39, 0.18)),
        ((0.885, 0.66), (0.63, 0.66)),
        ((0.885, 0.66), (0.63, 0.18)),
        ((0.885, 0.22), (0.66, 0.05)),
    ]
    for start, end in links:
        arrow(axis, start, end)
    figure.tight_layout(rect=(0, 0, 1, 0.95))
    figure.savefig(ASSETS / "use-case.png", bbox_inches="tight")
    plt.close(figure)


def make_activity() -> None:
    """报销审核活动图。"""
    figure, axis = new_figure("智审报销 · 报销审核活动图", (14, 18))

    def action(x: float, y: float, text: str, width: float = 0.38) -> None:
        box(axis, x - width / 2, y - 0.0375, width, 0.075, text, fontsize=10.5)

    # 主线节点
    axis.add_patch(Circle((0.5, 0.93), 0.027, facecolor=NAVY, edgecolor=NAVY, zorder=2))
    axis.text(0.55, 0.93, "开始", ha="left", va="center", fontsize=11, color=NAVY, fontproperties=FONT)
    action(0.5, 0.85, "员工建单、上传票据")
    action(0.5, 0.77, "提交报销单")
    action(0.5, 0.69, "规则检查：限额 / 缺票 / 重复 / 跨期")
    diamond(axis, 0.5, 0.60, "是否命中规则？")
    action(0.82, 0.60, "记录风险标记", 0.30)
    action(0.5, 0.51, "触发 AI 预审\n凭证 → 规则 → 制度 RAG → LLM → 决策")
    diamond(axis, 0.5, 0.41, "AI 是否可用？")
    action(0.18, 0.41, "规则兜底", 0.30)
    action(0.5, 0.32, "生成 AI 结论 / 引用 / 轨迹")
    action(0.5, 0.23, "审批人审核")
    diamond(axis, 0.5, 0.14, "是否通过？")
    action(0.18, 0.14, "退回修改", 0.28)
    action(0.82, 0.14, "财务登记 → 提交人确认领取", 0.30)
    axis.add_patch(Circle((0.82, 0.05), 0.027, facecolor=NAVY, edgecolor=NAVY, zorder=2))
    axis.text(0.86, 0.05, "结束", ha="left", va="center", fontsize=11, color=NAVY, fontproperties=FONT)

    # 主线箭头与分支
    arrow(axis, (0.5, 0.903), (0.5, 0.8875))
    arrow(axis, (0.5, 0.8125), (0.5, 0.8075))
    arrow(axis, (0.5, 0.7325), (0.5, 0.7275))
    arrow(axis, (0.5, 0.6525), (0.5, 0.652), "否")
    arrow(axis, (0.595, 0.60), (0.67, 0.60), "是")
    arrow(axis, (0.82, 0.5625), (0.82, 0.51))
    arrow(axis, (0.82, 0.51), (0.69, 0.51))
    arrow(axis, (0.5, 0.4725), (0.5, 0.462))
    arrow(axis, (0.5, 0.358), (0.5, 0.3575), "是")
    arrow(axis, (0.405, 0.41), (0.33, 0.41), "否")
    arrow(axis, (0.18, 0.3725), (0.18, 0.32))
    arrow(axis, (0.18, 0.32), (0.31, 0.32))
    arrow(axis, (0.5, 0.2825), (0.5, 0.2675))
    arrow(axis, (0.5, 0.1925), (0.5, 0.192))
    arrow(axis, (0.595, 0.14), (0.67, 0.14), "是")
    arrow(axis, (0.405, 0.14), (0.32, 0.14), "否")
    arrow(axis, (0.82, 0.1025), (0.82, 0.077))
    arrow(
        axis,
        (0.04, 0.14),
        (0.31, 0.77),
        "退回修改后重新提交",
        linestyle="--",
        connectionstyle="arc3,rad=-0.25",
    )
    figure.tight_layout(rect=(0, 0.03, 1, 0.95))
    figure.savefig(ASSETS / "activity.png", bbox_inches="tight")
    plt.close(figure)


def lifeline(
    axis: plt.Axes,
    x: float,
    title: str,
    *,
    label_y: float = 0.89,
    bottom: float = 0.08,
) -> None:
    """画参与者框、生命线和激活条。"""
    box(axis, x - 0.05, label_y, 0.10, 0.06, title, fontsize=9.5)
    axis.plot([x, x], [label_y, bottom], linestyle=(0, (3, 3)), color="#8A9AA8", linewidth=1)
    axis.add_patch(
        FancyBboxPatch(
            (x - 0.008, bottom + 0.06),
            0.016,
            label_y - bottom - 0.12,
            boxstyle="round,pad=0.0,rounding_size=0.004",
            facecolor="#DDF1EE",
            edgecolor="none",
            zorder=1,
        )
    )


def sequence_message(
    axis: plt.Axes,
    left: float,
    right: float,
    y: float,
    label: str,
    *,
    dashed: bool = False,
) -> None:
    """画一条时序消息。"""
    direction = 1 if right > left else -1
    start = (left + 0.012 * direction, y)
    end = (right - 0.012 * direction, y)
    axis.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=11,
            linewidth=1.1,
            color="#55758C",
            linestyle="--" if dashed else "-",
            zorder=3,
        )
    )
    axis.text(
        (left + right) / 2,
        y + 0.014,
        label,
        ha="center",
        va="bottom",
        fontsize=8.5,
        color="#2C4555",
        fontproperties=FONT,
        zorder=4,
    )


def make_sequence() -> None:
    """AI 预审时序图。"""
    figure, axis = new_figure("AI 预审工作流 · 时序图", (18, 12))
    xs = [0.06, 0.19, 0.32, 0.45, 0.58, 0.71, 0.84, 0.95]
    names = ["前端", "Expense\nAPI", "预审服务\nCelery", "LangGraph", "规则引擎", "制度检索", "LLM", "MySQL"]
    for x, name in zip(xs, names):
        lifeline(axis, x, name)
    messages = [
        (0, 1, 0.80, "1 提交报销单", False),
        (1, 7, 0.72, "2 保存单据", False),
        (1, 2, 0.64, "3 创建预审任务", False),
        (2, 3, 0.56, "4 执行 load→document→rule→rag→risk→decision", False),
        (3, 4, 0.48, "5 规则检查", False),
        (3, 5, 0.40, "6 检索制度条款", False),
        (3, 6, 0.32, "7 生成风险与引用", False),
        (3, 7, 0.22, "8 保存 run / step / 结论", False),
        (2, 1, 0.14, "9 返回结论/轨迹", True),
        (1, 0, 0.08, "10 展示结果", True),
    ]
    for left, right, y, label, dashed in messages:
        sequence_message(axis, xs[left], xs[right], y, label, dashed=dashed)
    figure.text(
        0.5,
        0.015,
        "异常分支：LLM 失败 / 超时 / JSON 非法 / 预算不足时，decision 使用规则兜底并标记 is_fallback。",
        ha="center",
        fontsize=10.5,
        color="#4A6477",
        fontproperties=FONT,
    )
    figure.tight_layout(rect=(0, 0.02, 1, 0.95))
    figure.savefig(ASSETS / "sequence-ai-review.png", bbox_inches="tight")
    plt.close(figure)


def make_collaboration() -> None:
    """AI 预审对象协作图。"""
    figure, axis = new_figure("AI 预审对象协作图", (16, 10))
    objects = {
        "ReviewController\n(API)": (0.12, 0.55),
        "ReviewService": (0.38, 0.75),
        "WorkflowEngine\n(LangGraph)": (0.62, 0.75),
        "RuleEngine": (0.84, 0.53),
        "PolicyRetriever": (0.84, 0.28),
        "RiskAgent\n(LLM)": (0.60, 0.12),
        "Decision": (0.36, 0.12),
        "MySQL\n(review/run/step)": (0.12, 0.20),
    }
    for label, (x, y) in objects.items():
        box(axis, x - 0.09, y - 0.045, 0.18, 0.09, label, fontsize=9.5)
    links = [
        ((0.21, 0.55), (0.29, 0.72), "1 触发"),
        ((0.47, 0.72), (0.53, 0.72), "2 创建 run"),
        ((0.71, 0.70), (0.80, 0.57), "3 规则"),
        ((0.71, 0.69), (0.80, 0.36), "4 检索"),
        ((0.62, 0.70), (0.62, 0.20), "5 LLM"),
        ((0.58, 0.70), (0.46, 0.17), "6 决策"),
        ((0.54, 0.70), (0.22, 0.24), "7 保存"),
        ((0.30, 0.70), (0.21, 0.59), "8 返回"),
    ]
    for start, end, label in links:
        arrow(axis, start, end, label, fontsize=8.5)
    figure.text(
        0.5,
        0.02,
        "对象协作图：ReviewService 负责编排，WorkflowEngine 调用规则、制度检索、LLM 和确定性决策，结果写回 MySQL。",
        ha="center",
        fontsize=10.5,
        color="#4A6477",
        fontproperties=FONT,
    )
    figure.tight_layout(rect=(0, 0.03, 1, 0.95))
    figure.savefig(ASSETS / "collaboration-ai-review.png", bbox_inches="tight")
    plt.close(figure)


def table_box(
    axis: plt.Axes,
    x: float,
    y: float,
    name: str,
    fields: str,
    *,
    width: float = 0.20,
    height: float = 0.16,
    fontsize: float = 7.5,
) -> None:
    """画一个数据库表框。"""
    axis.add_patch(
        FancyBboxPatch(
            (x, y),
            width,
            height,
            boxstyle="round,pad=0.006,rounding_size=0.012",
            facecolor="#F3F7FB",
            edgecolor="#2C6C8A",
            linewidth=1.1,
            zorder=2,
        )
    )
    axis.text(
        x + width / 2,
        y + height - 0.025,
        name,
        ha="center",
        va="top",
        fontsize=10.5,
        fontweight="bold",
        color=NAVY,
        fontproperties=FONT_BOLD_PROP,
        zorder=3,
    )
    axis.text(
        x + 0.01,
        y + height - 0.066,
        fields,
        ha="left",
        va="top",
        fontsize=fontsize,
        color="#1D3C55",
        linespacing=1.35,
        fontproperties=FONT,
        zorder=3,
    )


def make_er() -> None:
    """核心数据库 ER 图。"""
    figure, axis = new_figure("智审报销 · 核心数据库 ER 图", (18, 12))
    table_box(axis, 0.02, 0.79, "departments", "id\nname\nmanager_id\nis_active")
    table_box(axis, 0.29, 0.79, "users", "id\nusername\nrole\ndepartment_id\nis_active")
    table_box(axis, 0.56, 0.79, "approval_flows", "id\nname\nlevels\nis_default")
    table_box(axis, 0.80, 0.79, "rules", "id\nrule_type\naction\nseverity\nconfig")
    table_box(axis, 0.02, 0.51, "expense_items", "id\nexpense_id\ncategory_id\namount\ninvoice_no")
    table_box(axis, 0.29, 0.51, "expenses", "id\nexpense_no\nuser_id\ntotal_amount\nstatus")
    table_box(axis, 0.56, 0.51, "approvals", "id\nexpense_id\napprover_id\nflow_id\nstatus")
    table_box(axis, 0.80, 0.51, "expense_rule_hits", "id\nexpense_id\nrule_id\nseverity\nmessage")
    table_box(axis, 0.02, 0.23, "categories", "id\nname\ncode\nmax_amount\nexpense_type")
    table_box(axis, 0.29, 0.23, "ai_review_logs", "id\nexpense_id\nrisk_level\ndecision\nis_fallback")
    table_box(axis, 0.56, 0.23, "agent_investigations", "id\nexpense_id\nstatus\nreport\ntrace")
    table_box(axis, 0.80, 0.23, "attachments", "id\nexpense_item_id\nfile_path\nuploaded_by")
    table_box(axis, 0.29, 0.02, "workflow_runs", "id\nexpense_id\nreview_log_id\nstatus\ndecision")
    table_box(axis, 0.56, 0.02, "workflow_steps", "id\nrun_id\nnode\nstatus\nlatency_ms")
    relations = [
        ((0.22, 0.86), (0.29, 0.86), "1..*"),
        ((0.22, 0.80), (0.29, 0.76), "1..*"),
        ((0.38, 0.79), (0.38, 0.67), "1..*"),
        ((0.29, 0.58), (0.22, 0.58), "1..*"),
        ((0.22, 0.53), (0.22, 0.39), "1..*"),
        ((0.39, 0.51), (0.39, 0.39), "1..*"),
        ((0.56, 0.55), (0.49, 0.55), "1..*"),
        ((0.56, 0.79), (0.56, 0.67), "1..*"),
        ((0.80, 0.79), (0.80, 0.67), "1..*"),
        ((0.29, 0.76), (0.56, 0.58), "1..*"),
        ((0.39, 0.51), (0.39, 0.47), "1..*"),
        ((0.56, 0.51), (0.56, 0.39), "1..*"),
        ((0.80, 0.51), (0.80, 0.39), "1..*"),
        ((0.39, 0.23), (0.39, 0.18), "1..*"),
    ]
    for start, end, label in relations:
        arrow(axis, start, end, label, fontsize=8)
    figure.text(
        0.5,
        0.0,
        "核心表关系；另有 workflow_checkpoint*、document_extractions、expense_settlements、notifications、maintenance_runs 等表，详见数据库设计说明书。",
        ha="center",
        fontsize=9.5,
        color="#4A6477",
        fontproperties=FONT,
    )
    figure.tight_layout(rect=(0, 0.03, 1, 0.95))
    figure.savefig(ASSETS / "er-diagram.png", bbox_inches="tight")
    plt.close(figure)


def main() -> None:
    """生成全部设计图。"""
    ASSETS.mkdir(parents=True, exist_ok=True)
    make_architecture()
    make_usecase()
    make_activity()
    make_sequence()
    make_collaboration()
    make_er()
    print(f"wrote diagrams to {ASSETS}")


if __name__ == "__main__":
    main()

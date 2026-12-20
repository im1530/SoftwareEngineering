"""生成团队封面、项目标志、思维导图和核心类图。"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image, ImageDraw, ImageFont

ASSETS = Path(__file__).resolve().parents[1] / "assets"
FONT_REGULAR = "C:/Windows/Fonts/msyh.ttc"
FONT_BOLD = "C:/Windows/Fonts/msyhbd.ttc"
NAVY = (14, 42, 71)
TEAL = (48, 182, 164)
LIGHT = (232, 244, 255)


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    """加载微软雅黑字体。"""
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REGULAR, size=size)


def _center_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
) -> None:
    """按文字包围盒把文字居中绘制。"""
    box = draw.textbbox((0, 0), text, font=font)
    width = box[2] - box[0]
    height = box[3] - box[1]
    draw.text((xy[0] - width / 2, xy[1] - height / 2), text, font=font, fill=fill)


def make_logo() -> None:
    """生成 512x512 项目标志。"""
    image = Image.new("RGB", (512, 512), "white")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((24, 24, 488, 488), radius=96, fill=NAVY)
    draw.rounded_rectangle((48, 48, 464, 464), radius=76, outline=TEAL, width=8)
    draw.line([(184, 250), (238, 304), (342, 188)], fill=LIGHT, width=30, joint="curve")
    _center_text(draw, (256, 382), "智审", _font(86, bold=True), LIGHT)
    _center_text(draw, (256, 462), "EXPENSE AUDIT", _font(24, bold=True), TEAL)
    image.save(ASSETS / "project-logo.png")


def make_team_cover() -> None:
    """生成团队封面（一人团队代替首次合照）。"""
    cover = Image.new("RGB", (1400, 520), NAVY)
    draw = ImageDraw.Draw(cover)
    draw.rectangle((0, 0, 1400, 8), fill=TEAL)
    draw.rectangle((70, 80, 380, 390), fill="white")
    logo = Image.open(ASSETS / "project-logo.png").convert("RGB")
    logo = logo.resize((330, 330), Image.Resampling.LANCZOS)
    cover.paste(logo, (60, 70))
    draw.text((460, 86), "智审报销", font=_font(96, bold=True), fill=LIGHT)
    draw.text((470, 210), "AI Agent 财务报销审核系统", font=_font(42), fill=LIGHT)
    draw.text(
        (472, 290),
        "一人团队 · 叶彦均（3123004502）",
        font=_font(32),
        fill=(190, 225, 230),
    )
    draw.line((472, 346, 1280, 346), fill=TEAL, width=4)
    draw.text((472, 376), "规则优先 · 引用可查 · 人做决定", font=_font(30), fill=(190, 225, 230))
    draw.text((472, 438), "TEAM PROJECT 1 · 2026", font=_font(22, bold=True), fill=TEAL)
    cover.save(ASSETS / "team-cover.png")


def _box(
    axis: plt.Axes,
    x: float,
    y: float,
    width: float,
    height: float,
    text: str,
    *,
    facecolor: str,
    fontsize: int = 13,
    fontproperties: FontProperties | None = None,
) -> None:
    """画一个圆角文本框。"""
    patch = FancyBboxPatch(
        (x, y),
        width,
        height,
        boxstyle="round,pad=0.012,rounding_size=0.025",
        facecolor=facecolor,
        edgecolor="#FFFFFF",
        linewidth=1.5,
        zorder=2,
    )
    axis.add_patch(patch)
    axis.text(
        x + width / 2,
        y + height / 2,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
        color="#0E2A47",
        linespacing=1.60,
        zorder=3,
        fontproperties=fontproperties,
    )


def make_mind_map() -> None:
    """生成项目思维导图。"""
    font = FontProperties(fname=FONT_REGULAR)
    title_font = FontProperties(fname=FONT_BOLD)
    figure, axis = plt.subplots(figsize=(16, 10), dpi=150)
    figure.patch.set_facecolor("#F7FAFC")
    axis.set_xlim(0, 1)
    axis.set_ylim(0, 1)
    axis.axis("off")
    figure.suptitle(
        "智审报销 · 项目思维导图",
        fontproperties=title_font,
        fontsize=24,
        color="#0E2A47",
        y=0.97,
    )

    _box(
        axis,
        0.37,
        0.40,
        0.26,
        0.20,
        "智审报销\nAI Agent\n财务报销审核系统",
        facecolor="#DFF3F0",
        fontsize=17,
        fontproperties=title_font,
    )
    branches = [
        (0.02, 0.73, "真实痛点\n制度记不住 · 票据核不完\n结论说不清 · 审核靠经验", "#E8F1FB"),
        (0.02, 0.38, "用户角色\n员工 · 部门经理\n财务 · 老板 · 管理员", "#EAF7E8"),
        (0.02, 0.03, "核心功能\n报销/审批/结算/报表\n规则引擎 · 制度 RAG\nAI 预审 · ReAct 核查", "#FFF3E2"),
        (0.72, 0.73, "技术架构\nVue 3 · FastAPI · MySQL\nRedis · Celery · LangGraph\nChroma · DeepSeek", "#F0EAFB"),
        (0.72, 0.38, "创新点\n规则优先 + LLM 补位\n引用逐字可查\nAI 失败降级 · 只读 Agent", "#E8F7F4"),
        (0.72, 0.03, "迭代与验收\n507 后端测试 · 30 前端测试\n96 条评测案例 · 11 个迁移\nDocker / Nginx 部署", "#FDEFF2"),
    ]
    for x, y, text, color in branches:
        _box(axis, x, y, 0.26, 0.17, text, facecolor=color, fontsize=12, fontproperties=font)
        start = (0.37 if x < 0.37 else 0.63, 0.50)
        end = (x + 0.26 if x < 0.37 else x, y + 0.085)
        arrow = FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=16,
            linewidth=1.6,
            color="#30B6A4",
            connectionstyle="arc3,rad=0.10",
            zorder=1,
        )
        axis.add_patch(arrow)
    figure.tight_layout(rect=(0, 0, 1, 0.94))
    figure.savefig(ASSETS / "mind-map.png", bbox_inches="tight", facecolor=figure.get_facecolor())
    plt.close(figure)


def _class_box(
    axis: plt.Axes,
    x: float,
    y: float,
    name: str,
    fields: str,
    *,
    fontproperties: FontProperties,
    width: float = 0.24,
    height: float = 0.17,
    name_size: float = 12,
    field_size: float = 8.3,
) -> None:
    """画一个类框，类名加粗、字段小字。"""
    axis.add_patch(
        FancyBboxPatch(
            (x, y),
            width,
            height,
            boxstyle="round,pad=0.008,rounding_size=0.012",
            facecolor="#F3F7FB",
            edgecolor="#2C6C8A",
            linewidth=1.3,
            zorder=2,
        )
    )
    axis.text(
        x + width / 2,
        y + height - 0.024,
        name,
        ha="center",
        va="top",
        fontsize=name_size,
        fontweight="bold",
        color="#0E2A47",
        fontproperties=fontproperties,
        zorder=3,
    )
    axis.text(
        x + 0.012,
        y + height - 0.060,
        fields,
        ha="left",
        va="top",
        fontsize=field_size,
        color="#1D3C55",
        fontproperties=fontproperties,
        linespacing=1.45,
        zorder=3,
    )


def _relation(
    axis: plt.Axes,
    start: tuple[float, float],
    end: tuple[float, float],
    label: str = "",
    *,
    connectionstyle: str = "arc3,rad=0.0",
) -> None:
    """画一条带箭头和重数标签的关系线。"""
    axis.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=11,
            linewidth=1.1,
            color="#55758C",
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
            fontsize=7.5,
            color="#4A6477",
        )


def make_class_diagram() -> None:
    """生成核心领域类图（简化版）。"""
    font = FontProperties(fname=FONT_REGULAR)
    title_font = FontProperties(fname=FONT_BOLD)
    figure, axis = plt.subplots(figsize=(16, 11), dpi=150)
    figure.patch.set_facecolor("white")
    axis.set_xlim(0, 1)
    axis.set_ylim(0, 1)
    axis.axis("off")
    figure.suptitle(
        "智审报销 · 核心领域类图（简化版）",
        fontproperties=title_font,
        fontsize=23,
        color="#0E2A47",
        y=0.97,
    )

    _class_box(
        axis, 0.06, 0.80, "Department", "id\nname\nmanager_id",
        fontproperties=font, width=0.20, height=0.14, name_size=11, field_size=8,
    )
    _class_box(
        axis, 0.38, 0.80, "User", "id\nusername\nfull_name\nrole\ndepartment_id",
        fontproperties=font, width=0.24, height=0.14, name_size=11, field_size=8,
    )
    _class_box(
        axis, 0.37, 0.54, "Expense", "id\nexpense_no\nuser_id\ntitle\ntotal_amount\nstatus",
        fontproperties=font, width=0.26, height=0.15, name_size=13, field_size=8.5,
    )
    child_boxes = [
        (0.02, "ExpenseItem", "id\nexpense_id\ncategory_id\namount\ninvoice_no"),
        (0.22, "Approval", "id\nexpense_id\napprover_id\nlevel\nstatus"),
        (0.42, "RuleHit", "id\nexpense_id\nrule_id\nseverity\nmessage"),
        (0.62, "AiReview", "id\nexpense_id\nrisk_level\ndecision\nis_fallback"),
        (0.82, "AgentInvestigation", "id\nexpense_id\nstatus\nquestion\nreport"),
    ]
    for x, name, fields in child_boxes:
        _class_box(
            axis, x, 0.28, name, fields,
            fontproperties=font, width=0.16, height=0.16, name_size=10, field_size=7.2,
        )
    _class_box(
        axis, 0.02, 0.04, "Category", "id\nname\ncode\nmax_amount\nexpense_type",
        fontproperties=font, width=0.16, height=0.15, name_size=10, field_size=7.2,
    )
    _class_box(
        axis, 0.42, 0.04, "Rule", "id\nname\nrule_type\naction\nseverity",
        fontproperties=font, width=0.16, height=0.15, name_size=10, field_size=7.2,
    )

    _relation(axis, (0.26, 0.87), (0.38, 0.87), "1..*")
    _relation(axis, (0.50, 0.80), (0.50, 0.69), "1..*")
    _relation(axis, (0.40, 0.54), (0.10, 0.44))
    _relation(axis, (0.44, 0.54), (0.30, 0.44))
    _relation(axis, (0.50, 0.54), (0.50, 0.44))
    _relation(axis, (0.56, 0.54), (0.70, 0.44))
    _relation(axis, (0.60, 0.54), (0.90, 0.44))
    _relation(axis, (0.10, 0.19), (0.10, 0.28), "1..*")
    _relation(axis, (0.50, 0.19), (0.50, 0.28), "1..*")

    figure.text(
        0.5,
        0.015,
        "注：Expense 是聚合根，明细/审批/规则命中/AI 预审/Agent 核查都围绕单据展开；"
        "完整模型还含 ApprovalFlow、Attachment、WorkflowRun/Step、PolicyClause。",
        ha="center",
        fontsize=10.5,
        color="#4A6477",
        fontproperties=font,
    )
    figure.tight_layout(rect=(0, 0.03, 1, 0.95))
    figure.savefig(ASSETS / "class-diagram.png", bbox_inches="tight")
    plt.close(figure)


def main() -> None:
    """生成全部图片。"""
    ASSETS.mkdir(parents=True, exist_ok=True)
    make_logo()
    make_team_cover()
    make_mind_map()
    make_class_diagram()
    print(f"wrote images to {ASSETS}")


if __name__ == "__main__":
    main()

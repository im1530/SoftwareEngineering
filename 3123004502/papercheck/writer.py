"""答案文件的格式化与写入。"""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from papercheck.errors import AnswerWriteError


def format_score(score: float) -> str:
    """把分数夹到 [0, 1]，按四舍五入保留两位小数。"""
    clamped = min(max(score, 0.0), 1.0)
    quantized = Decimal(str(clamped)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{quantized:.2f}"


def write_answer(path: str, score: float) -> None:
    """把结果写入答案文件，结尾带换行。"""
    target = Path(path)
    if target.is_dir():
        raise AnswerWriteError(f"答案路径是目录而不是文件：{path}")

    try:
        target.write_text(f"{format_score(score)}\n", encoding="utf-8")
    except OSError as exc:
        raise AnswerWriteError(f"无法写入答案文件 {path}：{exc}") from exc

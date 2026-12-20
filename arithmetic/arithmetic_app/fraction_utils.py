"""分数、真分数和带分数的格式化与解析。"""
from __future__ import annotations

import re
from fractions import Fraction

from arithmetic_app.errors import ParseError

MIXED_SEPARATOR = "’"
_INTEGER_RE = re.compile(r"^[+-]?\d+$")
_MIXED_OR_FRACTION_RE = re.compile(r"^([+-]?)(?:(\d+)[’'′])?(\d+)/(\d+)$")


def format_fraction(value: Fraction) -> str:
    """把分数格式化为整数、真分数或带分数。"""
    if value.denominator == 1:
        return str(value.numerator)

    sign = "-" if value < 0 else ""
    absolute = abs(value)
    whole, remainder = divmod(absolute.numerator, absolute.denominator)
    if whole == 0:
        return f"{sign}{remainder}/{absolute.denominator}"
    return f"{sign}{whole}{MIXED_SEPARATOR}{remainder}/{absolute.denominator}"


def parse_fraction(text: str) -> Fraction:
    """解析整数、真分数或带分数；同时接受英文单引号和弯引号。"""
    compact = re.sub(r"\s+", "", text).replace("−", "-")
    if not compact:
        raise ParseError("数字为空")

    if _INTEGER_RE.match(compact):
        return Fraction(int(compact))

    match = _MIXED_OR_FRACTION_RE.match(compact)
    if match:
        sign, whole_text, numerator_text, denominator_text = match.groups()
        denominator = int(denominator_text)
        if denominator == 0:
            raise ParseError(f"分母不能为 0：{text}")
        fraction_part = Fraction(int(numerator_text), denominator)
        value = Fraction(int(whole_text)) + fraction_part if whole_text else fraction_part
        return -value if sign == "-" else value

    try:
        return Fraction(compact)
    except (ValueError, ZeroDivisionError) as exc:
        raise ParseError(f"无法解析数字：{text}") from exc


def is_proper_fraction(value: Fraction) -> bool:
    """判断是否为正的真分数（0 < value < 1）。"""
    return 0 < value < 1

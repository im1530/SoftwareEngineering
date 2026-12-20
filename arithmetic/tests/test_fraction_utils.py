"""分数格式化与解析测试。"""
from __future__ import annotations

import unittest
from fractions import Fraction

from arithmetic_app.errors import ParseError
from arithmetic_app.fraction_utils import (
    format_fraction,
    is_proper_fraction,
    parse_fraction,
)


class FractionUtilsTests(unittest.TestCase):
    """覆盖整数、真分数、带分数和异常输入。"""

    def test_format_integer(self) -> None:
        """整数不显示分母。"""
        self.assertEqual(format_fraction(Fraction(3, 1)), "3")

    def test_format_proper_fraction(self) -> None:
        """真分数写成 a/b。"""
        self.assertEqual(format_fraction(Fraction(3, 5)), "3/5")

    def test_format_mixed_number(self) -> None:
        """假分数转成带分数。"""
        self.assertEqual(format_fraction(Fraction(19, 8)), "2’3/8")

    def test_format_zero(self) -> None:
        """0 格式化为 0。"""
        self.assertEqual(format_fraction(Fraction(0)), "0")

    def test_format_negative_mixed(self) -> None:
        """负数带分数保留负号。"""
        self.assertEqual(format_fraction(Fraction(-19, 8)), "-2’3/8")

    def test_parse_mixed_curly_and_ascii(self) -> None:
        """同时接受弯引号和英文单引号。"""
        self.assertEqual(parse_fraction("2’3/8"), Fraction(19, 8))
        self.assertEqual(parse_fraction("2'3/8"), Fraction(19, 8))

    def test_parse_proper_fraction(self) -> None:
        """解析真分数。"""
        self.assertEqual(parse_fraction("7/24"), Fraction(7, 24))

    def test_parse_integer(self) -> None:
        """解析整数。"""
        self.assertEqual(parse_fraction("42"), Fraction(42))

    def test_parse_decimal(self) -> None:
        """解析小数。"""
        self.assertEqual(parse_fraction("0.5"), Fraction(1, 2))

    def test_parse_negative_mixed(self) -> None:
        """解析负数带分数。"""
        self.assertEqual(parse_fraction("-2’3/8"), Fraction(-19, 8))

    def test_parse_zero_denominator_raises(self) -> None:
        """分母为 0 抛出 ParseError。"""
        with self.assertRaises(ParseError):
            parse_fraction("1/0")

    def test_parse_invalid_text_raises(self) -> None:
        """无法解析的文本抛出 ParseError。"""
        with self.assertRaises(ParseError):
            parse_fraction("abc")
        with self.assertRaises(ParseError):
            parse_fraction("   ")

    def test_is_proper_fraction(self) -> None:
        """真分数的判定。"""
        self.assertTrue(is_proper_fraction(Fraction(1, 2)))
        self.assertFalse(is_proper_fraction(Fraction(0)))
        self.assertFalse(is_proper_fraction(Fraction(3, 2)))


if __name__ == "__main__":
    unittest.main()

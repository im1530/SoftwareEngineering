"""表达式、题目行和答案行解析测试。"""
from __future__ import annotations

import unittest
from fractions import Fraction

from arithmetic_app.errors import ParseError
from arithmetic_app.parser import (
    parse_answer_line,
    parse_exercise_line,
    parse_expression,
)


class ParserTests(unittest.TestCase):
    """覆盖优先级、括号、带分数和错误输入。"""

    def test_fraction_addition(self) -> None:
        """1/6 + 1/8 = 7/24。"""
        self.assertEqual(parse_expression("1/6 + 1/8").value, Fraction(7, 24))

    def test_precedence(self) -> None:
        """乘除优先于加减。"""
        self.assertEqual(parse_expression("1 + 2 × 3").value, 7)

    def test_parentheses(self) -> None:
        """括号改变运算顺序。"""
        self.assertEqual(parse_expression("(1 + 2) × 3").value, 9)

    def test_mixed_number_operand(self) -> None:
        """带分数参与运算。"""
        self.assertEqual(parse_expression("2’3/8 + 1/8").value, Fraction(5, 2))

    def test_division_expression(self) -> None:
        """除法表达式的值。"""
        self.assertEqual(parse_expression("1 ÷ 2").value, Fraction(1, 2))

    def test_parse_exercise_line(self) -> None:
        """解析题目行并去掉末尾等号。"""
        number, node = parse_exercise_line("1. 1/6 + 1/8 =")
        self.assertEqual(number, 1)
        self.assertEqual(node.value, Fraction(7, 24))

    def test_parse_exercise_line_without_equals(self) -> None:
        """也接受没有末尾等号的题目行。"""
        number, node = parse_exercise_line("2. (1 + 2) × 3")
        self.assertEqual(number, 2)
        self.assertEqual(node.value, 9)

    def test_parse_answer_line(self) -> None:
        """解析答案行中的带分数。"""
        number, value = parse_answer_line("3. 2’3/8")
        self.assertEqual(number, 3)
        self.assertEqual(value, Fraction(19, 8))

    def test_unbalanced_parenthesis_raises(self) -> None:
        """括号不闭合抛出 ParseError。"""
        with self.assertRaises(ParseError):
            parse_expression("(1 + 2 × 3")

    def test_division_by_zero_raises(self) -> None:
        """除数为 0 抛出 ParseError。"""
        with self.assertRaises(ParseError):
            parse_expression("1 ÷ 0")

    def test_invalid_character_raises(self) -> None:
        """非法字符抛出 ParseError。"""
        with self.assertRaises(ParseError):
            parse_expression("1 + $")

    def test_invalid_exercise_line_raises(self) -> None:
        """题目行格式错误。"""
        with self.assertRaises(ParseError):
            parse_exercise_line("没有编号的题目")

    def test_invalid_answer_line_raises(self) -> None:
        """答案行格式错误。"""
        with self.assertRaises(ParseError):
            parse_answer_line("没有编号的答案")

    def test_empty_expression_raises(self) -> None:
        """空表达式抛出 ParseError。"""
        with self.assertRaises(ParseError):
            parse_expression("   ")

    def test_trailing_tokens_raise(self) -> None:
        """表达式末尾有多余 token 时抛出 ParseError。"""
        with self.assertRaises(ParseError):
            parse_expression("1 2")

    def test_missing_closing_parenthesis_token_raises(self) -> None:
        """括号内解析完后遇到非右括号 token。"""
        with self.assertRaises(ParseError):
            parse_expression("(1 + 2 3)")

    def test_factor_requires_number_or_left_parenthesis(self) -> None:
        """因子位置出现运算符时抛出 ParseError。"""
        with self.assertRaises(ParseError):
            parse_expression("1 + × 2")

    def test_empty_exercise_expression_raises(self) -> None:
        """题目行只有编号和等号时抛出 ParseError。"""
        with self.assertRaises(ParseError):
            parse_exercise_line("1. =")


if __name__ == "__main__":
    unittest.main()

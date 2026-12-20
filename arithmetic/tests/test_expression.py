"""表达式树、计算和去重规范测试。"""
from __future__ import annotations

import unittest
from fractions import Fraction

from arithmetic_app.expression import ExpressionNode


def leaf(value: int) -> ExpressionNode:
    """测试辅助：构造整数叶子。"""
    return ExpressionNode.leaf(Fraction(value))


class ExpressionTests(unittest.TestCase):
    """覆盖节点值、输出文本和交换律去重。"""

    def test_binary_values(self) -> None:
        """四则运算的节点值。"""
        self.assertEqual(ExpressionNode.binary("+", leaf(1), leaf(2)).value, 3)
        self.assertEqual(ExpressionNode.binary("-", leaf(3), leaf(2)).value, 1)
        self.assertEqual(ExpressionNode.binary("×", leaf(3), leaf(2)).value, 6)
        self.assertEqual(ExpressionNode.binary("÷", leaf(1), leaf(2)).value, Fraction(1, 2))

    def test_invalid_operator_raises(self) -> None:
        """非法运算符抛出 ValueError。"""
        with self.assertRaises(ValueError):
            ExpressionNode.binary("?", leaf(1), leaf(2))

    def test_division_by_zero_raises(self) -> None:
        """除数为 0 抛出 ZeroDivisionError。"""
        with self.assertRaises(ZeroDivisionError):
            ExpressionNode.binary("÷", leaf(1), leaf(0))

    def test_operator_count(self) -> None:
        """运算符个数按内部节点统计。"""
        node = ExpressionNode.binary(
            "+", leaf(1), ExpressionNode.binary("×", leaf(2), leaf(3))
        )
        self.assertEqual(node.operator_count(), 2)
        self.assertEqual(leaf(1).operator_count(), 0)

    def test_to_text_preserves_tree_parentheses(self) -> None:
        """输出文本用括号表达树结构。"""
        node = ExpressionNode.binary(
            "+", leaf(3), ExpressionNode.binary("+", leaf(2), leaf(1))
        )
        self.assertEqual(node.to_text(), "3 + (2 + 1)")

    def test_commutative_plus_duplicate(self) -> None:
        """交换 + 的左右操作数视为重复。"""
        first = ExpressionNode.binary("+", leaf(23), leaf(45))
        second = ExpressionNode.binary("+", leaf(45), leaf(23))
        self.assertEqual(first.canonical_key(), second.canonical_key())

    def test_commutative_multiply_duplicate(self) -> None:
        """交换 × 的左右操作数视为重复。"""
        first = ExpressionNode.binary("×", leaf(6), leaf(8))
        second = ExpressionNode.binary("×", leaf(8), leaf(6))
        self.assertEqual(first.canonical_key(), second.canonical_key())

    def test_associative_example_is_duplicate(self) -> None:
        """3+(2+1) 与 1+2+3 视为重复。"""
        grouped = ExpressionNode.binary(
            "+", leaf(3), ExpressionNode.binary("+", leaf(2), leaf(1))
        )
        left_chain = ExpressionNode.binary(
            "+", ExpressionNode.binary("+", leaf(1), leaf(2)), leaf(3)
        )
        self.assertEqual(grouped.canonical_key(), left_chain.canonical_key())

    def test_different_association_is_not_duplicate(self) -> None:
        """1+2+3 与 3+2+1 不视为重复。"""
        first = ExpressionNode.binary(
            "+", ExpressionNode.binary("+", leaf(1), leaf(2)), leaf(3)
        )
        second = ExpressionNode.binary(
            "+", ExpressionNode.binary("+", leaf(3), leaf(2)), leaf(1)
        )
        self.assertNotEqual(first.canonical_key(), second.canonical_key())

    def test_non_commutative_operators_keep_order(self) -> None:
        """减法和除法的左右顺序不可交换。"""
        first = ExpressionNode.binary("÷", leaf(1), leaf(2))
        second = ExpressionNode.binary("÷", leaf(2), leaf(1))
        self.assertNotEqual(first.canonical_key(), second.canonical_key())


if __name__ == "__main__":
    unittest.main()

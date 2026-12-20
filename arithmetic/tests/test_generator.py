"""题目生成、约束、去重和规模测试。"""
from __future__ import annotations

import random
import unittest
from fractions import Fraction

from arithmetic_app.errors import GenerationError
from arithmetic_app.generator import (
    build_random_expression,
    generate_questions,
    random_operand,
)
from arithmetic_app.expression import ExpressionNode


def walk(node: ExpressionNode):
    """递归遍历表达式节点。"""
    yield node
    if not node.is_leaf:
        yield from walk(node.left)
        yield from walk(node.right)


class GeneratorTests(unittest.TestCase):
    """覆盖生成约束、去重和一万道题的规模。"""

    def test_generated_questions_satisfy_constraints(self) -> None:
        """检查运算符个数、非负、除法和值域约束。"""
        questions = generate_questions(300, 10, rng=random.Random(42))
        self.assertEqual(len(questions), 300)
        self.assertEqual(len({q.canonical_key() for q in questions}), 300)

        for question in questions:
            self.assertGreaterEqual(question.operator_count(), 1)
            self.assertLessEqual(question.operator_count(), 3)
            for node in walk(question):
                self.assertGreaterEqual(node.value, Fraction(0))
                if node.op == "-":
                    self.assertGreaterEqual(node.left.value, node.right.value)
                if node.op == "÷":
                    self.assertNotEqual(node.right.value, 0)
                    self.assertTrue(Fraction(0) < node.value < Fraction(1))
                if node.is_leaf:
                    self.assertLess(node.value, Fraction(10))
                    self.assertLess(node.value.denominator, 10)

    def test_generate_10000_unique(self) -> None:
        """一次运行生成一万道题且全部不重复。"""
        questions = generate_questions(10000, 10, rng=random.Random(2026))
        self.assertEqual(len(questions), 10000)
        self.assertEqual(len({q.canonical_key() for q in questions}), 10000)

    def test_reproducible_with_seed(self) -> None:
        """相同随机种子生成相同题目序列。"""
        first = generate_questions(50, 10, rng=random.Random(7))
        second = generate_questions(50, 10, rng=random.Random(7))
        self.assertEqual(
            [q.canonical_key() for q in first],
            [q.canonical_key() for q in second],
        )

    def test_small_range_generates_ten(self) -> None:
        """范围为 1 时可以生成少量题目（只有 0）。"""
        questions = generate_questions(10, 1, rng=random.Random(2026))
        self.assertEqual(len(questions), 10)
        self.assertEqual(len({q.canonical_key() for q in questions}), 10)

    def test_generate_rejects_non_positive_arguments(self) -> None:
        """非法题目数量或范围抛出 GenerationError。"""
        with self.assertRaises(GenerationError):
            generate_questions(0, 10)
        with self.assertRaises(GenerationError):
            generate_questions(5, 0)

    def test_generate_gives_up_when_exhausted(self) -> None:
        """允许测试限制尝试次数，验证无法继续时抛出错误。"""
        with self.assertRaises(GenerationError):
            generate_questions(100, 1, max_attempts=10)

    def test_operand_rejects_bad_range(self) -> None:
        """随机操作数直接拒绝非法范围。"""
        with self.assertRaises(GenerationError):
            random_operand(random.Random(0), 0)

    def test_build_expression_rejects_bad_operator_count(self) -> None:
        """表达式构建器拒绝超过 3 个运算符。"""
        with self.assertRaises(GenerationError):
            build_random_expression(random.Random(0), 10, 4)


if __name__ == "__main__":
    unittest.main()

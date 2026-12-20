"""小学四则运算题目的随机生成与去重。"""
from __future__ import annotations

import random
from fractions import Fraction

from arithmetic_app.errors import GenerationError
from arithmetic_app.expression import OPERATORS, ExpressionNode
from arithmetic_app.fraction_utils import is_proper_fraction

MAX_OPERATORS = 3
MAX_ATTEMPTS_PER_QUESTION = 200


def random_operand(rng: random.Random, range_limit: int) -> Fraction:
    """在 [0, range_limit) 内生成自然数或分数。"""
    if range_limit < 1:
        raise GenerationError("数值范围必须为正整数")

    if range_limit == 1 or rng.random() < 0.55:
        return Fraction(rng.randint(0, range_limit - 1), 1)

    numerator = rng.randint(1, range_limit - 1)
    denominator = rng.randint(1, range_limit - 1)
    return Fraction(numerator, denominator)


def build_random_expression(
    rng: random.Random,
    range_limit: int,
    operator_count: int,
) -> ExpressionNode | None:
    """生成恰好含 operator_count 个运算符的表达式；不满足约束返回 None。"""
    if operator_count < 0 or operator_count > MAX_OPERATORS:
        raise GenerationError(f"运算符个数必须在 0~{MAX_OPERATORS} 之间")
    if operator_count == 0:
        return ExpressionNode.leaf(random_operand(rng, range_limit))

    left_count = rng.randint(0, operator_count - 1)
    right_count = operator_count - 1 - left_count
    left = build_random_expression(rng, range_limit, left_count)
    if left is None:
        return None
    right = build_random_expression(rng, range_limit, right_count)
    if right is None:
        return None

    op = rng.choice(OPERATORS)
    if op == "-" and left.value < right.value:
        return None
    if op == "÷":
        if right.value == 0 or not is_proper_fraction(left.value / right.value):
            return None

    return ExpressionNode.binary(op, left, right)


def generate_questions(
    count: int,
    range_limit: int,
    *,
    rng: random.Random | None = None,
    max_attempts: int | None = None,
) -> list[ExpressionNode]:
    """生成 count 道不重复题目（按 +/× 交换律比较）。"""
    if count < 1:
        raise GenerationError("题目数量必须为正整数")
    if range_limit < 1:
        raise GenerationError("数值范围必须为正整数")

    generator = rng or random.Random()
    limit = max_attempts or max(1000, count * MAX_ATTEMPTS_PER_QUESTION)
    seen: set[str] = set()
    questions: list[ExpressionNode] = []
    attempts = 0

    while len(questions) < count:
        attempts += 1
        if attempts > limit:
            raise GenerationError(
                f"在范围 {range_limit} 内无法生成 {count} 道不重复题目"
            )

        operator_count = generator.randint(1, MAX_OPERATORS)
        node = build_random_expression(generator, range_limit, operator_count)
        if node is None:
            continue

        key = node.canonical_key()
        if key in seen:
            continue
        seen.add(key)
        questions.append(node)

    return questions

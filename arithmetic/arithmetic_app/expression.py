"""表达式树：求值、输出、规范化去重。"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from arithmetic_app.fraction_utils import format_fraction

OPERATORS = ("+", "-", "×", "÷")


@dataclass(frozen=True)
class ExpressionNode:
    """一个二元表达式节点；叶子节点没有左右子树。"""

    value: Fraction
    op: str | None = None
    left: ExpressionNode | None = None
    right: ExpressionNode | None = None

    @classmethod
    def leaf(cls, value: Fraction) -> ExpressionNode:
        """构造数字叶子节点。"""
        return cls(value=value)

    @classmethod
    def binary(cls, op: str, left: ExpressionNode, right: ExpressionNode) -> ExpressionNode:
        """构造二元运算节点，并计算节点的精确值。"""
        if op not in OPERATORS:
            raise ValueError(f"不支持的运算符：{op}")
        if op == "+":
            value = left.value + right.value
        elif op == "-":
            value = left.value - right.value
        elif op == "×":
            value = left.value * right.value
        else:
            if right.value == 0:
                raise ZeroDivisionError("除数不能为 0")
            value = left.value / right.value
        return cls(value=value, op=op, left=left, right=right)

    @property
    def is_leaf(self) -> bool:
        """是否为叶子节点。"""
        return self.op is None

    def operator_count(self) -> int:
        """统计表达式中的运算符个数。"""
        if self.is_leaf:
            return 0
        return 1 + self.left.operator_count() + self.right.operator_count()

    def canonical_key(self) -> str:
        """生成去重用的规范形式：只允许交换 + 和 × 的左右操作数。"""
        if self.is_leaf:
            return f"N[{self.value.numerator}/{self.value.denominator}]"

        if self.op in ("+", "×"):
            first, second = sorted(
                (self.left.canonical_key(), self.right.canonical_key())
            )
            return f"{self.op}[{first},{second}]"
        return f"{self.op}[{self.left.canonical_key()},{self.right.canonical_key()}]"

    def to_text(self) -> str:
        """转成带空格、能表达树结构的算式文本（去掉最外层括号）。"""
        return _render(self, root=True)


def _render(node: ExpressionNode, *, root: bool) -> str:
    """递归渲染表达式；非根二元节点保留括号以表达原树结构。"""
    if node.is_leaf:
        return format_fraction(node.value)

    inner = f"{_render(node.left, root=False)} {node.op} {_render(node.right, root=False)}"
    return inner if root else f"({inner})"

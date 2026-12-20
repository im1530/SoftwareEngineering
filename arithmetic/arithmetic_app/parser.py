"""四则运算表达式和答案文件的解析。"""
from __future__ import annotations

import re
from dataclasses import dataclass
from fractions import Fraction

from arithmetic_app.errors import ParseError
from arithmetic_app.expression import ExpressionNode
from arithmetic_app.fraction_utils import parse_fraction

_NUMBER_RE = re.compile(r"(?:\d+[’'′])?\d+/\d+|\d+")
_OPERATOR_MAP = {
    "+": "+",
    "-": "-",
    "−": "-",
    "×": "×",
    "*": "×",
    "÷": "÷",
    "/": "÷",
}
_EXERCISE_RE = re.compile(r"^\s*(\d+)\.\s*(.*?)\s*$")
_ANSWER_RE = re.compile(r"^\s*(\d+)\.\s*(.+?)\s*$")


@dataclass(frozen=True)
class Token:
    """词法单元：NUM、OP、LPAREN、RPAREN。"""

    kind: str
    value: Fraction | str


def _tokenize(text: str) -> list[Token]:
    """把表达式文本切成数字、运算符和括号。"""
    tokens: list[Token] = []
    index = 0
    while index < len(text):
        char = text[index]
        if char.isspace():
            index += 1
            continue
        if char == "(":
            tokens.append(Token("LPAREN", char))
            index += 1
            continue
        if char == ")":
            tokens.append(Token("RPAREN", char))
            index += 1
            continue
        if char in _OPERATOR_MAP:
            tokens.append(Token("OP", _OPERATOR_MAP[char]))
            index += 1
            continue

        match = _NUMBER_RE.match(text, index)
        if match:
            tokens.append(Token("NUM", parse_fraction(match.group(0))))
            index = match.end()
            continue
        raise ParseError(f"无法识别的字符：{char!r}")

    if not tokens:
        raise ParseError("表达式为空")
    return tokens


class _Parser:  # pylint: disable=too-few-public-methods
    """递归下降解析器，支持 ×/÷ 优先于 +/- 的常规优先级。"""

    def __init__(self, tokens: list[Token]):
        self._tokens = tokens
        self._index = 0

    def parse(self) -> ExpressionNode:
        """解析完整表达式，并要求所有 token 都被消费。"""
        node = self._parse_expression()
        if self._index != len(self._tokens):
            raise ParseError("表达式末尾存在多余内容")
        return node

    def _peek(self) -> Token | None:
        """查看当前 token。"""
        if self._index >= len(self._tokens):
            return None
        return self._tokens[self._index]

    def _consume(self) -> Token:
        """消费当前 token。"""
        token = self._peek()
        if token is None:
            raise ParseError("表达式意外结束")
        self._index += 1
        return token

    def _parse_expression(self) -> ExpressionNode:
        """解析加减层级。"""
        node = self._parse_term()
        while True:
            token = self._peek()
            if token is None or token.kind != "OP" or token.value not in ("+", "-"):
                break
            operator = self._consume().value
            right = self._parse_term()
            node = _combine(str(operator), node, right)
        return node

    def _parse_term(self) -> ExpressionNode:
        """解析乘除层级。"""
        node = self._parse_factor()
        while True:
            token = self._peek()
            if token is None or token.kind != "OP" or token.value not in ("×", "÷"):
                break
            operator = self._consume().value
            right = self._parse_factor()
            node = _combine(str(operator), node, right)
        return node

    def _parse_factor(self) -> ExpressionNode:
        """解析数字或括号表达式。"""
        token = self._consume()
        if token.kind == "NUM":
            return ExpressionNode.leaf(token.value)  # type: ignore[arg-type]
        if token.kind == "LPAREN":
            node = self._parse_expression()
            closing = self._consume()
            if closing.kind != "RPAREN":
                raise ParseError("括号没有正确闭合")
            return node
        raise ParseError("此处需要一个数字或左括号")


def _combine(operator: str, left: ExpressionNode, right: ExpressionNode) -> ExpressionNode:
    """组合两个表达式节点，并把除零错误转换为 ParseError。"""
    try:
        return ExpressionNode.binary(operator, left, right)
    except (ZeroDivisionError, ValueError) as exc:
        raise ParseError(str(exc)) from exc


def parse_expression(text: str) -> ExpressionNode:
    """解析一个表达式文本。"""
    return _Parser(_tokenize(text)).parse()


def parse_exercise_line(line: str) -> tuple[int, ExpressionNode]:
    """解析 Exercises.txt 中的一行：`编号. 表达式 =`。"""
    match = _EXERCISE_RE.match(line)
    if not match:
        raise ParseError(f"题目行格式错误：{line!r}")
    number = int(match.group(1))
    expression_text = match.group(2).strip()
    if expression_text.endswith("="):
        expression_text = expression_text[:-1].rstrip()
    if not expression_text:
        raise ParseError(f"题目表达式为空：{line!r}")
    return number, parse_expression(expression_text)


def parse_answer_line(line: str) -> tuple[int, Fraction]:
    """解析 Answers.txt 中的一行：`编号. 答案`。"""
    match = _ANSWER_RE.match(line)
    if not match:
        raise ParseError(f"答案行格式错误：{line!r}")
    number = int(match.group(1))
    answer_text = match.group(2).strip()
    return number, parse_fraction(answer_text)

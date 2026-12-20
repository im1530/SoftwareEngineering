"""题目文件、答案文件和判卷文件的读写。"""
from __future__ import annotations

from pathlib import Path
from typing import Iterable

from arithmetic_app.errors import FileError
from arithmetic_app.expression import ExpressionNode
from arithmetic_app.fraction_utils import format_fraction


def read_lines(path: str | Path) -> list[str]:
    """读取文本文件并去掉空行。"""
    try:
        content = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise FileError(f"无法读取文件 {path}：{exc}") from exc
    return [line for line in content.splitlines() if line.strip()]


def _write_lines(path: Path, lines: Iterable[str]) -> None:
    """用 UTF-8 写入多行文本，行尾统一为 LF。"""
    try:
        with path.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write("\n".join(lines))
            handle.write("\n")
    except OSError as exc:
        raise FileError(f"无法写入文件 {path}：{exc}") from exc


def write_questions(
    exercise_path: str | Path,
    answer_path: str | Path,
    questions: list[ExpressionNode],
) -> None:
    """把题目和答案分别写入 Exercises.txt 与 Answers.txt。"""
    exercise_lines = [
        f"{index}. {node.to_text()} ="
        for index, node in enumerate(questions, start=1)
    ]
    answer_lines = [
        f"{index}. {format_fraction(node.value)}"
        for index, node in enumerate(questions, start=1)
    ]
    _write_lines(Path(exercise_path), exercise_lines)
    _write_lines(Path(answer_path), answer_lines)


def write_text(path: str | Path, text: str) -> None:
    """把一段文本写入指定文件。"""
    try:
        with Path(path).open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    except OSError as exc:
        raise FileError(f"无法写入文件 {path}：{exc}") from exc

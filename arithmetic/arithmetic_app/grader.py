"""读取题目与答案文件，判卷并生成 Grade.txt。"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from arithmetic_app.errors import ParseError
from arithmetic_app.file_io import read_lines, write_text
from arithmetic_app.parser import parse_answer_line, parse_exercise_line


@dataclass(frozen=True)
class GradeResult:
    """一次判卷的结果。"""

    correct: tuple[int, ...]
    wrong: tuple[int, ...]


def grade_files(exercise_path: str | Path, answer_path: str | Path) -> GradeResult:
    """按题目编号逐题计算正确答案，并与答案文件比较。"""
    exercise_lines = read_lines(exercise_path)
    answer_lines = read_lines(answer_path)
    if not exercise_lines:
        raise ParseError("题目文件为空")

    exercises = {}
    for line in exercise_lines:
        number, node = parse_exercise_line(line)
        if number in exercises:
            raise ParseError(f"题目编号重复：{number}")
        exercises[number] = node

    answers = {}
    for line in answer_lines:
        number, value = parse_answer_line(line)
        if number in answers:
            raise ParseError(f"答案编号重复：{number}")
        answers[number] = value

    correct: list[int] = []
    wrong: list[int] = []
    for number in sorted(exercises):
        expected = exercises[number].value
        if answers.get(number) == expected:
            correct.append(number)
        else:
            wrong.append(number)
    return GradeResult(tuple(correct), tuple(wrong))


def format_grade(result: GradeResult) -> str:
    """生成 Grade.txt 的固定格式文本。"""
    correct_ids = ", ".join(str(number) for number in result.correct)
    wrong_ids = ", ".join(str(number) for number in result.wrong)
    return (
        f"Correct: {len(result.correct)} ({correct_ids})\n"
        f"Wrong: {len(result.wrong)} ({wrong_ids})\n"
    )


def write_grade_file(path: str | Path, result: GradeResult) -> None:
    """把判卷结果写入 Grade.txt。"""
    write_text(path, format_grade(result))

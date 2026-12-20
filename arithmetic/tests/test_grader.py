"""判卷逻辑、Grade.txt 格式和输入异常测试。"""
from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

from arithmetic_app.errors import FileError, ParseError
from arithmetic_app.grader import (
    GradeResult,
    format_grade,
    grade_files,
    write_grade_file,
)


class GraderTests(unittest.TestCase):
    """覆盖全对、有错、缺答案和重复编号。"""

    def _write_pair(self, exercise: str, answer: str) -> tuple[Path, Path]:
        """在临时目录里写题目和答案文件。"""
        temp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, temp, ignore_errors=True)
        root = Path(temp)
        exercise_path = root / "Exercises.txt"
        answer_path = root / "Answers.txt"
        exercise_path.write_text(exercise, encoding="utf-8")
        answer_path.write_text(answer, encoding="utf-8")
        return exercise_path, answer_path

    def test_grade_correct_and_wrong(self) -> None:
        """正确和错误题目分别统计。"""
        exercise_path, answer_path = self._write_pair(
            "1. 1/2 + 1/4 =\n2. 1 + 2 =\n3. 2’3/8 - 1/8 =\n",
            "1. 3/4\n2. 4\n3. 2’1/4\n",
        )
        result = grade_files(exercise_path, answer_path)
        self.assertEqual(result.correct, (1, 3))
        self.assertEqual(result.wrong, (2,))

    def test_format_grade(self) -> None:
        """Grade.txt 的固定格式。"""
        result = GradeResult(correct=(1, 3), wrong=(2,))
        self.assertEqual(format_grade(result), "Correct: 2 (1, 3)\nWrong: 1 (2)\n")

    def test_write_grade_file(self) -> None:
        """判卷结果写入文件。"""
        exercise_path, answer_path = self._write_pair(
            "1. 1 + 1 =\n",
            "1. 2\n",
        )
        result = grade_files(exercise_path, answer_path)
        output = exercise_path.parent / "Grade.txt"
        write_grade_file(output, result)
        self.assertEqual(
            output.read_text(encoding="utf-8"),
            "Correct: 1 (1)\nWrong: 0 ()\n",
        )

    def test_missing_answer_is_wrong(self) -> None:
        """答案文件中缺少某题时，该题算错。"""
        exercise_path, answer_path = self._write_pair(
            "1. 1 + 1 =\n2. 2 + 2 =\n",
            "1. 2\n",
        )
        result = grade_files(exercise_path, answer_path)
        self.assertEqual(result.correct, (1,))
        self.assertEqual(result.wrong, (2,))

    def test_empty_exercise_file_raises(self) -> None:
        """题目文件为空时抛出 ParseError。"""
        exercise_path, answer_path = self._write_pair("", "1. 2\n")
        with self.assertRaises(ParseError):
            grade_files(exercise_path, answer_path)

    def test_duplicate_question_number_raises(self) -> None:
        """题目编号重复时抛出 ParseError。"""
        exercise_path, answer_path = self._write_pair(
            "1. 1 + 1 =\n1. 2 + 2 =\n",
            "1. 2\n",
        )
        with self.assertRaises(ParseError):
            grade_files(exercise_path, answer_path)

    def test_invalid_answer_line_raises(self) -> None:
        """答案行不合法时抛出 ParseError。"""
        exercise_path, answer_path = self._write_pair(
            "1. 1 + 1 =\n",
            "这不是答案\n",
        )
        with self.assertRaises(ParseError):
            grade_files(exercise_path, answer_path)

    def test_duplicate_answer_number_raises(self) -> None:
        """答案编号重复时抛出 ParseError。"""
        exercise_path, answer_path = self._write_pair(
            "1. 1 + 1 =\n",
            "1. 2\n1. 3\n",
        )
        with self.assertRaises(ParseError):
            grade_files(exercise_path, answer_path)

    def test_missing_file_raises_file_error(self) -> None:
        """题目文件不存在时抛出 FileError。"""
        temp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, temp, ignore_errors=True)
        with self.assertRaises(FileError):
            grade_files(Path(temp) / "missing.txt", Path(temp) / "a.txt")


if __name__ == "__main__":
    unittest.main()

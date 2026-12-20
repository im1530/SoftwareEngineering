"""题目/答案文件写入与文本读取测试。"""
from __future__ import annotations

import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from unittest import mock

from arithmetic_app.errors import FileError
from arithmetic_app.expression import ExpressionNode
from arithmetic_app.file_io import read_lines, write_questions, write_text


class FileIoTests(unittest.TestCase):
    """覆盖文本写入、空行处理和文件异常。"""

    def test_write_questions_format(self) -> None:
        """题目/答案按固定编号格式写入。"""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            questions = [
                ExpressionNode.leaf(Fraction(2)),
                ExpressionNode.binary(
                    "÷",
                    ExpressionNode.leaf(Fraction(1)),
                    ExpressionNode.leaf(Fraction(2)),
                ),
            ]
            write_questions(root / "Exercises.txt", root / "Answers.txt", questions)
            self.assertEqual(
                (root / "Exercises.txt").read_text(encoding="utf-8"),
                "1. 2 =\n2. 1 ÷ 2 =\n",
            )
            self.assertEqual(
                (root / "Answers.txt").read_text(encoding="utf-8"),
                "1. 2\n2. 1/2\n",
            )

    def test_read_lines_skips_blank_lines(self) -> None:
        """读取文本时跳过空行。"""
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "lines.txt"
            path.write_text("\n第一行\n\n第二行\n", encoding="utf-8")
            self.assertEqual(read_lines(path), ["第一行", "第二行"])

    def test_read_missing_file_raises(self) -> None:
        """读取不存在的文件抛出 FileError。"""
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(FileError):
                read_lines(Path(temp) / "missing.txt")

    def test_write_text_oserror_is_wrapped(self) -> None:
        """写盘失败会被包装成 FileError。"""
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "out.txt"
            with mock.patch.object(Path, "open", side_effect=OSError("磁盘只读")):
                with self.assertRaises(FileError):
                    write_text(path, "内容")

    def test_write_questions_oserror_is_wrapped(self) -> None:
        """题目写入失败时抛出 FileError。"""
        with tempfile.TemporaryDirectory() as temp:
            with mock.patch.object(Path, "open", side_effect=OSError("磁盘只读")):
                with self.assertRaises(FileError):
                    write_questions(
                        Path(temp) / "e.txt",
                        Path(temp) / "a.txt",
                        [ExpressionNode.leaf(Fraction(1))],
                    )


if __name__ == "__main__":
    unittest.main()

"""命令行入口测试：生成、判卷、参数校验和子进程启动。"""
from __future__ import annotations

import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from arithmetic_app.grader import grade_files
from main import main

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    """覆盖两个模式、参数错误和主入口。"""

    def setUp(self) -> None:
        """切到临时目录，避免污染项目文件。"""
        self._old_cwd = os.getcwd()
        self._temp = tempfile.mkdtemp()
        os.chdir(self._temp)

    def tearDown(self) -> None:
        """恢复工作目录并清理临时文件。"""
        os.chdir(self._old_cwd)
        shutil.rmtree(self._temp, ignore_errors=True)

    def _run(self, args: list[str]) -> tuple[int, str]:
        """调用 main 并合并捕获标准输出和标准错误。"""
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = main(args)
        return code, stdout.getvalue() + stderr.getvalue()

    def test_generate_mode(self) -> None:
        """生成模式写出题目和答案，且答案自洽。"""
        code, _ = self._run(["-n", "8", "-r", "10"])
        self.assertEqual(code, 0)
        self.assertTrue(Path("Exercises.txt").exists())
        self.assertTrue(Path("Answers.txt").exists())
        result = grade_files("Exercises.txt", "Answers.txt")
        self.assertEqual(len(result.correct), 8)
        self.assertEqual(result.wrong, ())

    def test_generate_missing_range(self) -> None:
        """生成模式缺少 -r 时返回 2 并给出帮助。"""
        code, output = self._run(["-n", "5"])
        self.assertEqual(code, 2)
        self.assertIn("必须同时提供", output)

    def test_generate_missing_count(self) -> None:
        """生成模式缺少 -n 时返回 2。"""
        code, output = self._run(["-r", "10"])
        self.assertEqual(code, 2)
        self.assertIn("必须同时提供", output)

    def test_generate_invalid_numbers(self) -> None:
        """题目数或范围不是正整数时返回 2。"""
        for args in (["-n", "0", "-r", "10"], ["-n", "5", "-r", "0"]):
            code, output = self._run(args)
            self.assertEqual(code, 2)
            self.assertIn("正整数", output)

    def test_no_arguments_prints_help(self) -> None:
        """无参数时打印帮助并返回 2。"""
        code, output = self._run([])
        self.assertEqual(code, 2)
        self.assertIn("usage", output.lower())

    def test_grade_mode(self) -> None:
        """判卷模式写出 Grade.txt。"""
        Path("Exercises.txt").write_text(
            "1. 1 + 1 =\n2. 2 × 3 =\n", encoding="utf-8"
        )
        Path("Answers.txt").write_text("1. 2\n2. 7\n", encoding="utf-8")
        code, _ = self._run(["-e", "Exercises.txt", "-a", "Answers.txt"])
        self.assertEqual(code, 0)
        self.assertEqual(
            Path("Grade.txt").read_text(encoding="utf-8"),
            "Correct: 1 (1)\nWrong: 1 (2)\n",
        )

    def test_grade_missing_answer_file(self) -> None:
        """判卷模式缺少 -a 时返回 2。"""
        code, output = self._run(["-e", "Exercises.txt"])
        self.assertEqual(code, 2)
        self.assertIn("必须同时提供", output)

    def test_grade_invalid_file_returns_one(self) -> None:
        """文件不存在等业务错误返回 1。"""
        code, output = self._run(["-e", "missing.txt", "-a", "missing.txt"])
        self.assertEqual(code, 1)
        self.assertIn("错误", output)

    def test_generate_and_grade_in_one_run(self) -> None:
        """同时给出生成和判卷参数时依次执行。"""
        code, _ = self._run(
            [
                "-n",
                "3",
                "-r",
                "10",
                "-e",
                "Exercises.txt",
                "-a",
                "Answers.txt",
            ]
        )
        self.assertEqual(code, 0)
        self.assertEqual(
            Path("Grade.txt").read_text(encoding="utf-8"),
            "Correct: 3 (1, 2, 3)\nWrong: 0 ()\n",
        )

    def test_generation_error_returns_one(self) -> None:
        """范围太小无法生成足够多题目时返回 1。"""
        code, output = self._run(["-n", "200", "-r", "1"])
        self.assertEqual(code, 1)
        self.assertIn("错误", output)

    def test_subprocess_entry(self) -> None:
        """以进程方式启动 main.py 时退出码和文件正确。"""
        result = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "main.py"), "-n", "2", "-r", "10"],
            cwd=self._temp,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0)
        self.assertTrue(Path("Exercises.txt").exists())
        self.assertTrue(Path("Answers.txt").exists())


if __name__ == "__main__":
    unittest.main()

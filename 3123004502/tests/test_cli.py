"""命令行入口和错误处理测试。"""
from __future__ import annotations

import contextlib
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from main import main

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    """覆盖参数、成功路径、异常退出和答案文件保护。"""

    def setUp(self) -> None:
        """创建两篇简单文本，供命令行测试使用。"""
        self._temp = tempfile.mkdtemp()
        self.root = Path(self._temp)
        self.original = self.root / "original.txt"
        self.copied = self.root / "copied.txt"
        self.answer = self.root / "answer.txt"
        self.original.write_text("今天天气很好，我们一起去图书馆学习。", encoding="utf-8")
        self.copied.write_text("今天天气很好，我们一起去图书馆学习。", encoding="utf-8")

    def tearDown(self) -> None:
        """清理临时目录。"""
        shutil.rmtree(self._temp, ignore_errors=True)

    def _run(self, args: list[str]) -> tuple[int, str]:
        """在捕获标准错误的条件下调用 main。"""
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            code = main(args)
        return code, stderr.getvalue()

    def test_argument_count_errors(self) -> None:
        """参数不是三个时返回 2。"""
        for args in ([], ["a"], ["a", "b"], ["a", "b", "c", "d"]):
            code, message = self._run(args)
            self.assertEqual(code, 2)
            self.assertIn("用法", message)

    def test_success_writes_answer(self) -> None:
        """成功执行时写入两位小数并返回 0。"""
        code, message = self._run(
            [str(self.original), str(self.copied), str(self.answer)]
        )
        self.assertEqual(code, 0)
        self.assertEqual(message, "")
        self.assertEqual(self.answer.read_text(encoding="utf-8"), "1.00\n")

    def test_missing_input_keeps_existing_answer(self) -> None:
        """输入缺失时返回 1，已有答案不被覆盖。"""
        self.answer.write_text("keep\n", encoding="utf-8")
        code, message = self._run(
            [str(self.original), str(self.root / "missing.txt"), str(self.answer)]
        )
        self.assertEqual(code, 1)
        self.assertIn("不存在", message)
        self.assertEqual(self.answer.read_text(encoding="utf-8"), "keep\n")

    def test_directory_as_answer_returns_error(self) -> None:
        """答案路径是目录时返回 1。"""
        code, _ = self._run(
            [str(self.original), str(self.copied), str(self.root)]
        )
        self.assertEqual(code, 1)

    def test_empty_input_returns_error(self) -> None:
        """规范化后为空时返回 1。"""
        empty = self.root / "empty.txt"
        empty.write_text("。。。！？", encoding="utf-8")
        code, _ = self._run(
            [str(self.original), str(empty), str(self.answer)]
        )
        self.assertEqual(code, 1)

    def test_html_input_is_supported(self) -> None:
        """HTML 格式的抄袭版也能参与计算。"""
        html_path = self.root / "copied.html"
        html_path.write_text(
            '<html><body><td class="blob-code">今天天气很好，我们一起去图书馆学习。</td></body></html>',
            encoding="utf-8",
        )
        code, _ = self._run(
            [str(self.original), str(html_path), str(self.answer)]
        )
        self.assertEqual(code, 0)
        self.assertEqual(self.answer.read_text(encoding="utf-8"), "1.00\n")

    def test_broad_exception_is_caught(self) -> None:
        """未预期异常也转成友好提示和退出码 1。"""
        with mock.patch("main.similarity", side_effect=RuntimeError("内部错误")):
            code, message = self._run(
                [str(self.original), str(self.copied), str(self.answer)]
            )
        self.assertEqual(code, 1)
        self.assertIn("内部错误", message)

    def test_oserror_is_caught(self) -> None:
        """直接抛出的 OSError 也返回 1。"""
        with mock.patch("main.similarity", side_effect=OSError("磁盘故障")):
            code, message = self._run(
                [str(self.original), str(self.copied), str(self.answer)]
            )
        self.assertEqual(code, 1)
        self.assertIn("磁盘故障", message)

    def test_subprocess_entry(self) -> None:
        """以进程方式启动 main.py 时退出码和结果正确。"""
        result = subprocess.run(
            [
                sys.executable,
                "main.py",
                str(self.original),
                str(self.copied),
                str(self.answer),
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(self.answer.read_text(encoding="utf-8"), "1.00\n")


if __name__ == "__main__":
    unittest.main()

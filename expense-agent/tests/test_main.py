"""命令行入口测试。"""
from __future__ import annotations

import contextlib
import io
import unittest
from unittest import mock

import main as cli
from expense_agent.errors import AgentConfigError, AgentRunError, DataError


class MainTests(unittest.TestCase):
    """覆盖参数解析、配置/数据错误和两种运行模式。"""

    def test_build_parser(self) -> None:
        """解析单次提问、数据目录和会话 ID。"""
        args = cli.build_parser().parse_args(["-q", "问题", "--data-dir", "data", "--thread-id", "t"])
        self.assertEqual(args.question, "问题")
        self.assertEqual(args.data_dir, "data")
        self.assertEqual(args.thread_id, "t")

    def test_config_error_returns_two(self) -> None:
        """配置错误返回 2。"""
        stderr = io.StringIO()
        with mock.patch.object(cli, "load_settings", side_effect=AgentConfigError("缺 key")):
            with contextlib.redirect_stderr(stderr):
                code = cli.main([])
        self.assertEqual(code, 2)
        self.assertIn("缺 key", stderr.getvalue())

    def test_run_once_success(self) -> None:
        """单次提问模式返回 0。"""
        agent = object()
        with mock.patch.object(cli, "load_settings", return_value=object()):
            with mock.patch.object(cli.ExpenseDataset, "load", return_value=object()):
                with mock.patch.object(cli, "ExpenseAgent", return_value=agent):
                    with mock.patch.object(cli, "run_once") as run_once:
                        code = cli.main(["-q", "你好"])
        self.assertEqual(code, 0)
        run_once.assert_called_once()

    def test_interactive_mode(self) -> None:
        """无问题参数时进入交互模式。"""
        with mock.patch.object(cli, "load_settings", return_value=object()):
            with mock.patch.object(cli.ExpenseDataset, "load", return_value=object()):
                with mock.patch.object(cli, "ExpenseAgent", return_value=object()):
                    with mock.patch.object(cli, "run_interactive") as interactive:
                        code = cli.main([])
        self.assertEqual(code, 0)
        interactive.assert_called_once()

    def test_run_error_returns_one(self) -> None:
        """Agent 运行错误返回 1。"""
        with mock.patch.object(cli, "load_settings", return_value=object()):
            with mock.patch.object(cli.ExpenseDataset, "load", return_value=object()):
                with mock.patch.object(cli, "ExpenseAgent", return_value=object()):
                    with mock.patch.object(cli, "run_once", side_effect=AgentRunError("失败")):
                        code = cli.main(["-q", "你好"])
        self.assertEqual(code, 1)

    def test_data_error_returns_two(self) -> None:
        """数据加载错误返回 2。"""
        with mock.patch.object(cli, "load_settings", return_value=object()):
            with mock.patch.object(cli.ExpenseDataset, "load", side_effect=DataError("坏数据")):
                code = cli.main(["-q", "你好"])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()

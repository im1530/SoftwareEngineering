"""命令行对话界面测试。"""
from __future__ import annotations

import unittest

from expense_agent.chat import print_turn, run_interactive, run_once
from expense_agent.dataset import ExpenseDataset
from expense_agent.errors import AgentRunError
from expense_agent.graph import AgentTurn


class _FakeAgent:  # pylint: disable=too-few-public-methods
    """返回固定结果的 Agent 替身。"""

    def __init__(self, *, error: bool = False):
        self.calls: list[tuple[str, str]] = []
        self.error = error

    def run_turn(self, question: str, *, thread_id: str) -> AgentTurn:
        """记录调用并返回固定报告。"""
        self.calls.append((question, thread_id))
        if self.error:
            raise AgentRunError("模拟运行失败")
        return AgentTurn(
            report="测试报告",
            trace=[
                {
                    "tool": "get_expense_overview",
                    "args": {"expense_id": 25},
                    "status": "success",
                    "result": "x" * 600,
                }
            ],
            prompt_tokens=1,
            completion_tokens=2,
            model="fake-model",
        )


class ChatTests(unittest.TestCase):
    """覆盖输出渲染、交互命令和错误处理。"""

    def setUp(self) -> None:
        """加载数据。"""
        self.dataset = ExpenseDataset.load()

    def test_print_turn_shows_trace_and_report(self) -> None:
        """输出包含工具名、截断结果、报告和 token。"""
        turn = AgentTurn(
            report="报告内容",
            trace=[
                {
                    "tool": "search_policy",
                    "args": {"query": "发票"},
                    "status": "success",
                    "result": "y" * 600,
                }
            ],
            prompt_tokens=3,
            completion_tokens=4,
            model="fake-model",
        )
        lines: list[str] = []
        print_turn(turn, output=lines.append)
        text = "\n".join(lines)
        self.assertIn("[工具] search_policy", text)
        self.assertIn("...", text)
        self.assertIn("Agent> 报告内容", text)
        self.assertIn("tokens：3+4", text)

    def test_run_interactive_commands_and_reset(self) -> None:
        """交互式命令能查看单据、重置上下文并处理问题。"""
        agent = _FakeAgent()
        answers = iter(["/list", "/help", "核查 25 号", "/reset", "继续问", "/exit"])
        lines: list[str] = []
        run_interactive(
            agent,
            self.dataset,
            input_func=lambda _prompt: next(answers),
            output=lines.append,
        )
        text = "\n".join(lines)
        self.assertIn("#25", text)
        self.assertIn("报销核查 Agent v0.1", text)
        self.assertIn("已开始新的对话上下文", text)
        self.assertIn("Agent> 测试报告", text)
        self.assertEqual(len(agent.calls), 2)
        self.assertNotEqual(agent.calls[0][1], agent.calls[1][1])

    def test_run_interactive_handles_agent_error(self) -> None:
        """AgentRunError 只打印错误，不退出对话。"""
        agent = _FakeAgent(error=True)
        answers = iter(["会失败的提问", "/exit"])
        lines: list[str] = []
        run_interactive(
            agent,
            self.dataset,
            input_func=lambda _prompt: next(answers),
            output=lines.append,
        )
        self.assertTrue(any("错误：模拟运行失败" in line for line in lines))

    def test_run_interactive_handles_eof(self) -> None:
        """遇到 EOF 时正常退出。"""
        def raise_eof(_prompt: str) -> str:
            raise EOFError

        lines: list[str] = []
        run_interactive(
            _FakeAgent(),
            self.dataset,
            input_func=raise_eof,
            output=lines.append,
        )
        self.assertIn("报销核查 Agent v0.1", lines[0])

    def test_run_once(self) -> None:
        """单次问答调用 Agent 并打印。"""
        agent = _FakeAgent()
        lines: list[str] = []
        turn = run_once(agent, "你好", thread_id="t1", output=lines.append)
        self.assertEqual(turn.report, "测试报告")
        self.assertEqual(agent.calls[0][0], "你好")
        self.assertIn("Agent> 测试报告", "\n".join(lines))


if __name__ == "__main__":
    unittest.main()

"""Agent 消息解析、运行入口和配置测试。"""
from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from expense_agent.config import Settings, load_settings
from expense_agent.dataset import ExpenseDataset
from expense_agent.errors import AgentConfigError, AgentRunError
from expense_agent.graph import ExpenseAgent


class _FakeGraph:
    """没有模型调用的图替身，用于验证消息切片。"""

    def __init__(self) -> None:
        self.previous = [
            HumanMessage(content="旧问题"),
            AIMessage(content="旧回答"),
        ]
        self.invoked = False

    def get_state(self, config):  # pylint: disable=unused-argument
        """返回已有消息。"""
        return SimpleNamespace(values={"messages": list(self.previous)})

    def invoke(self, state, *, config):  # pylint: disable=unused-argument
        """追加本轮用户消息和一条最终回答。"""
        self.invoked = True
        return {
            "messages": self.previous
            + [HumanMessage(content=state["messages"][0]["content"]), AIMessage(content="新回答")]
        }


class GraphTests(unittest.TestCase):
    """覆盖消息解析、多轮切片和配置读取。"""

    def setUp(self) -> None:
        """构造不调用模型的 Agent 对象。"""
        self.dataset = ExpenseDataset.load()
        self.settings = Settings(
            api_key="test-key",
            base_url="https://example.invalid",
            model="fake-model",
            timeout_seconds=1.0,
        )

    def test_parse_messages_with_tool_trace(self) -> None:
        """AIMessage 的 tool_calls 和 ToolMessage 能组成轨迹。"""
        agent = ExpenseAgent(self.dataset, self.settings, graph=object())
        tool_call = AIMessage(
            content="",
            tool_calls=[
                {
                    "name": "get_expense_overview",
                    "args": {"expense_id": 25},
                    "id": "call-1",
                    "type": "tool_call",
                }
            ],
            response_metadata={"token_usage": {"prompt_tokens": 10, "completion_tokens": 2}},
        )
        tool_result = ToolMessage(
            content='{"id": 25}',
            tool_call_id="call-1",
            name="get_expense_overview",
        )
        final = AIMessage(
            content="核查完成",
            response_metadata={"token_usage": {"prompt_tokens": 20, "completion_tokens": 3}},
        )
        turn = agent.parse_messages([tool_call, tool_result, final])
        self.assertEqual(turn.report, "核查完成")
        self.assertEqual(len(turn.trace), 1)
        self.assertEqual(turn.trace[0]["tool"], "get_expense_overview")
        self.assertEqual(turn.trace[0]["result"], '{"id": 25}')
        self.assertEqual(turn.prompt_tokens, 30)
        self.assertEqual(turn.completion_tokens, 5)

    def test_parse_messages_no_report(self) -> None:
        """没有最终 AI 文本时报告为空。"""
        agent = ExpenseAgent(self.dataset, self.settings, graph=object())
        turn = agent.parse_messages([HumanMessage(content="你好")])
        self.assertEqual(turn.report, "")

    def test_run_turn_with_fake_graph(self) -> None:
        """run_turn 只解析本轮新增的消息。"""
        fake = _FakeGraph()
        agent = ExpenseAgent(self.dataset, self.settings, graph=fake)
        turn = agent.run_turn("新问题", thread_id="test-thread")
        self.assertEqual(turn.report, "新回答")
        self.assertEqual(turn.trace, [])
        self.assertTrue(fake.invoked)

    def test_run_turn_empty_question(self) -> None:
        """空问题抛出 AgentRunError。"""
        agent = ExpenseAgent(self.dataset, self.settings, graph=object())
        with self.assertRaises(AgentRunError):
            agent.run_turn("  ", thread_id="test-thread")

    def test_build_graph_without_network(self) -> None:
        """构造 DeepSeek + ReAct 图不发起网络请求。"""
        agent = ExpenseAgent(self.dataset, self.settings)
        self.assertIsNotNone(agent._graph)  # pylint: disable=protected-access

    def test_load_settings_missing_key(self) -> None:
        """缺少 API Key 时抛出配置错误。"""
        with tempfile.TemporaryDirectory() as temp:
            env_file = Path(temp) / ".env"
            env_file.write_text("", encoding="utf-8")
            with mock.patch.dict(os.environ, {}, clear=True):
                with self.assertRaises(AgentConfigError):
                    load_settings(env_file=env_file)

    def test_load_settings_from_custom_env(self) -> None:
        """从指定 .env 读取模型配置。"""
        with tempfile.TemporaryDirectory() as temp:
            env_file = Path(temp) / ".env"
            env_file.write_text(
                "DEEPSEEK_API_KEY=sk-test\n"
                "DEEPSEEK_BASE_URL=https://example.invalid\n"
                "DEEPSEEK_MODEL=fake-model\n",
                encoding="utf-8",
            )
            with mock.patch.dict(os.environ, {}, clear=True):
                settings = load_settings(env_file=env_file)
        self.assertEqual(settings.api_key, "sk-test")
        self.assertEqual(settings.model, "fake-model")


if __name__ == "__main__":
    unittest.main()

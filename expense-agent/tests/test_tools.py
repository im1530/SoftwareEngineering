"""LangChain 工具和工具额度测试。"""
from __future__ import annotations

import json
import unittest

from expense_agent.dataset import ExpenseDataset
from expense_agent.tools import ToolBudget, build_tools


class ToolsTests(unittest.TestCase):
    """覆盖工具调用、JSON 返回和调用额度。"""

    def setUp(self) -> None:
        """加载数据并构造带额度的工具集。"""
        self.dataset = ExpenseDataset.load()
        self.budget = ToolBudget(4)
        self.tools = {tool.name: tool for tool in build_tools(self.dataset, self.budget)}

    def test_tool_names(self) -> None:
        """工具集包含六个只读工具。"""
        self.assertEqual(
            set(self.tools),
            {
                "list_expenses",
                "get_expense_overview",
                "search_policy",
                "find_similar_expenses",
                "get_approval_trail",
                "check_invoice_duplicate",
            },
        )

    def test_list_expenses_tool(self) -> None:
        """list_expenses 返回六张单据。"""
        data = json.loads(self.tools["list_expenses"].invoke({}))
        self.assertEqual(len(data), 6)

    def test_expense_overview_tool(self) -> None:
        """get_expense_overview 返回单据统计。"""
        data = json.loads(self.tools["get_expense_overview"].invoke({"expense_id": 25}))
        self.assertEqual(data["id"], 25)
        self.assertEqual(data["rule_hits"][0]["severity"], "high")

    def test_search_policy_tool(self) -> None:
        """search_policy 返回制度条款。"""
        data = json.loads(
            self.tools["search_policy"].invoke({"query": "餐饮费 限额"})
        )
        self.assertEqual(data[0]["clause_id"], "3.3")

    def test_find_similar_tool(self) -> None:
        """find_similar_expenses 找到 22 和 23 的重复明细。"""
        data = json.loads(
            self.tools["find_similar_expenses"].invoke({"expense_id": 22})
        )
        self.assertEqual(data[0]["expense_id"], 23)

    def test_approval_and_invoice_tools(self) -> None:
        """审批轨迹和发票查重工具返回可序列化结果。"""
        approvals = json.loads(
            self.tools["get_approval_trail"].invoke({"expense_id": 21})
        )
        duplicates = json.loads(
            self.tools["check_invoice_duplicate"].invoke({"expense_id": 25})
        )
        self.assertEqual(approvals[0]["status"], "rejected")
        self.assertEqual(duplicates, [])

    def test_budget_blocks_extra_calls(self) -> None:
        """超过额度后工具返回错误，而不是继续读数据。"""
        budget = ToolBudget(1)
        tools = {tool.name: tool for tool in build_tools(self.dataset, budget)}
        first = json.loads(tools["list_expenses"].invoke({}))
        second = json.loads(tools["get_expense_overview"].invoke({"expense_id": 25}))
        self.assertIsInstance(first, list)
        self.assertIn("error", second)

    def test_budget_reset(self) -> None:
        """重置后可以重新调用工具。"""
        budget = ToolBudget(1)
        tools = {tool.name: tool for tool in build_tools(self.dataset, budget)}
        tools["list_expenses"].invoke({})
        budget.reset()
        data = json.loads(tools["list_expenses"].invoke({}))
        self.assertEqual(len(data), 6)


if __name__ == "__main__":
    unittest.main()

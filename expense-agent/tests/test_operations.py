"""只读工具操作测试。"""
from __future__ import annotations

import unittest

from expense_agent import operations
from expense_agent.dataset import ExpenseDataset


class OperationsTests(unittest.TestCase):
    """覆盖单据、相似单、审批和发票重复查询。"""

    def setUp(self) -> None:
        """加载演示数据。"""
        self.dataset = ExpenseDataset.load()

    def test_list_expenses(self) -> None:
        """列出全部单据并包含编号 25。"""
        expenses = operations.list_expenses(self.dataset)
        self.assertEqual(len(expenses), 6)
        self.assertEqual(expenses[-1]["id"], 25)

    def test_expense_overview(self) -> None:
        """25 号单据包含规则命中与票面金额。"""
        overview = operations.get_expense_overview(self.dataset, 25)
        self.assertEqual(overview["rule_hits"][0]["code"], "check_invoice_amount")
        self.assertEqual(overview["items"][0]["invoice_amount"], "34.50")

    def test_expense_overview_missing(self) -> None:
        """不存在的单据返回错误对象。"""
        overview = operations.get_expense_overview(self.dataset, 999)
        self.assertIn("error", overview)

    def test_find_similar_expenses(self) -> None:
        """22 和 23 号单据有同人同日同类别同金额的明细。"""
        matches = operations.find_similar_expenses(self.dataset, 22)
        self.assertEqual([item["expense_id"] for item in matches], [23])

    def test_find_similar_expenses_none(self) -> None:
        """25 号单据没有相似单。"""
        self.assertEqual(operations.find_similar_expenses(self.dataset, 25), [])

    def test_find_similar_missing(self) -> None:
        """不存在的单据返回错误对象。"""
        result = operations.find_similar_expenses(self.dataset, 999)
        self.assertIn("error", result[0])

    def test_approval_trail_rejected(self) -> None:
        """21 号单据有驳回记录。"""
        approvals = operations.get_approval_trail(self.dataset, 21)
        self.assertEqual(approvals[0]["status"], "rejected")
        self.assertIn("票据不齐全", approvals[0]["comment"])

    def test_approval_trail_empty(self) -> None:
        """25 号单据暂无审批记录。"""
        self.assertEqual(operations.get_approval_trail(self.dataset, 25), [])

    def test_invoice_duplicate_none(self) -> None:
        """25 号单据的发票号没有重复。"""
        self.assertEqual(operations.check_invoice_duplicate(self.dataset, 25), [])

    def test_invoice_duplicate_missing(self) -> None:
        """不存在的单据返回错误对象。"""
        result = operations.check_invoice_duplicate(self.dataset, 999)
        self.assertIn("error", result[0])


if __name__ == "__main__":
    unittest.main()

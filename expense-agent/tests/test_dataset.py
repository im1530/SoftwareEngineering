"""本地数据和制度检索测试。"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from expense_agent.dataset import ExpenseDataset
from expense_agent.errors import DataError


class DatasetTests(unittest.TestCase):
    """覆盖数据加载、制度解析和关键词检索。"""

    def setUp(self) -> None:
        """加载一次演示数据供测试复用。"""
        self.dataset = ExpenseDataset.load()

    def test_load_expenses_and_policy(self) -> None:
        """演示数据包含 6 张单据和 33 条制度。"""
        self.assertEqual(len(self.dataset.expenses), 6)
        self.assertEqual(len(self.dataset.clauses), 33)

    def test_get_expense(self) -> None:
        """按编号查找单据。"""
        expense = self.dataset.get_expense(25)
        self.assertIsNotNone(expense)
        assert expense is not None
        self.assertEqual(expense["title"], "客户招待餐报销")

    def test_get_missing_expense(self) -> None:
        """不存在的单据返回 None。"""
        self.assertIsNone(self.dataset.get_expense(999))

    def test_search_policy_for_meal_limit(self) -> None:
        """餐饮限额问题优先命中 3.3。"""
        hits = self.dataset.search_policy("餐饮费 限额")
        self.assertTrue(hits)
        self.assertEqual(hits[0]["clause_id"], "3.3")
        self.assertIn("业务招待餐", hits[0]["text"])

    def test_search_policy_for_invoice_amount(self) -> None:
        """发票金额低于明细的问题命中 2.2。"""
        hits = self.dataset.search_policy("发票金额低于明细")
        self.assertIn("2.2", [hit["clause_id"] for hit in hits])

    def test_search_policy_empty_query(self) -> None:
        """空查询返回空列表。"""
        self.assertEqual(self.dataset.search_policy(""), [])

    def test_load_missing_files_raises(self) -> None:
        """缺失数据目录时抛出 DataError。"""
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(DataError):
                ExpenseDataset.load(Path(temp))


if __name__ == "__main__":
    unittest.main()

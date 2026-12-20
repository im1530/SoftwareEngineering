"""把只读操作包装成 LangChain 工具，并限制单轮工具调用次数。"""
from __future__ import annotations

import json
import threading
from typing import Any, Callable

from langchain_core.tools import tool

from expense_agent import operations
from expense_agent.dataset import ExpenseDataset

MAX_TOOL_CALLS = 4


class ToolBudget:
    """单轮对话的工具调用硬上限，防止模型绕开提示词无限调用。"""

    def __init__(self, max_calls: int = MAX_TOOL_CALLS):
        self.max_calls = max_calls
        self.used = 0
        self._lock = threading.Lock()

    def reset(self) -> None:
        """每轮对话开始时重置额度。"""
        with self._lock:
            self.used = 0

    def claim(self) -> bool:
        """领取一次工具调用额度。"""
        with self._lock:
            if self.used >= self.max_calls:
                return False
            self.used += 1
            return True


def _json(data: Any) -> str:
    """工具返回值统一转 JSON 字符串。"""
    return json.dumps(data, ensure_ascii=False, default=str)


def _budget_error() -> str:
    """工具额度耗尽时的稳定返回。"""
    return _json({"error": "本轮工具调用次数已达上限，请根据已有结果直接汇总"})


def build_tools(
    dataset: ExpenseDataset,
    budget: ToolBudget | None = None,
) -> list[Callable[..., str]]:
    """构造只读工具列表；每个工具都受 ToolBudget 约束。"""
    current_budget = budget or ToolBudget()

    @tool
    def list_expenses() -> str:
        """列出当前演示数据中的所有单据编号、标题、提交人、金额和状态。"""
        if not current_budget.claim():
            return _budget_error()
        return _json(operations.list_expenses(dataset))

    @tool
    def get_expense_overview(expense_id: int) -> str:
        """查看单据概览：标题、提交人、金额、状态、明细和已有规则命中。"""
        if not current_budget.claim():
            return _budget_error()
        return _json(operations.get_expense_overview(dataset, expense_id))

    @tool
    def search_policy(query: str) -> str:
        """按自然语言问题检索制度条款，返回 clause_id、条款原文、匹配分数和关键词。"""
        if not current_budget.claim():
            return _budget_error()
        return _json(operations.search_policy(dataset, query))

    @tool
    def find_similar_expenses(expense_id: int) -> str:
        """查找同提交人、同日期、同类别、同金额的其他单据明细。"""
        if not current_budget.claim():
            return _budget_error()
        return _json(operations.find_similar_expenses(dataset, expense_id))

    @tool
    def get_approval_trail(expense_id: int) -> str:
        """查看单据的审批层级、状态、审批人和审批意见。"""
        if not current_budget.claim():
            return _budget_error()
        return _json(operations.get_approval_trail(dataset, expense_id))

    @tool
    def check_invoice_duplicate(expense_id: int) -> str:
        """检查当前单据的发票号是否在同一提交人的其他单据中出现。"""
        if not current_budget.claim():
            return _budget_error()
        return _json(operations.check_invoice_duplicate(dataset, expense_id))

    return [
        list_expenses,
        get_expense_overview,
        search_policy,
        find_similar_expenses,
        get_approval_trail,
        check_invoice_duplicate,
    ]

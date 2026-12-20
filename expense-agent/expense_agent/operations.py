"""只读查询操作：单据、制度、历史单、审批和凭证号。"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Any

from expense_agent.dataset import ExpenseDataset


def _amount(value: Any) -> Decimal:
    """把演示数据中的金额字符串转成 Decimal 做精确比较。"""
    try:
        return Decimal(str(value or "0"))
    except (InvalidOperation, ValueError):
        return Decimal("0")


def _expense_or_error(dataset: ExpenseDataset, expense_id: int) -> dict[str, Any] | dict:
    """查找单据，找不到时返回可读的错误对象。"""
    expense = dataset.get_expense(expense_id)
    if expense is None:
        return {"error": f"未找到单据 {expense_id}，可用单据：{_available_ids(dataset)}"}
    return expense


def _available_ids(dataset: ExpenseDataset) -> list[int]:
    """当前演示数据的单据编号列表。"""
    return sorted(int(expense["id"]) for expense in dataset.expenses)


def list_expenses(dataset: ExpenseDataset) -> list[dict[str, Any]]:
    """列出所有演示单据的简要信息。"""
    return [
        {
            "id": expense["id"],
            "expense_no": expense["expense_no"],
            "title": expense["title"],
            "user_name": expense["user_name"],
            "total_amount": expense["total_amount"],
            "status": expense["status"],
        }
        for expense in sorted(dataset.expenses, key=lambda item: int(item["id"]))
    ]


def get_expense_overview(dataset: ExpenseDataset, expense_id: int) -> dict[str, Any]:
    """返回单据、明细、已有规则命中；不返回审批轨迹。"""
    expense = _expense_or_error(dataset, expense_id)
    if "error" in expense and "id" not in expense:
        return expense
    return {
        "id": expense["id"],
        "expense_no": expense["expense_no"],
        "title": expense["title"],
        "user_id": expense["user_id"],
        "user_name": expense["user_name"],
        "department": expense["department"],
        "total_amount": expense["total_amount"],
        "status": expense["status"],
        "description": expense["description"],
        "submitted_at": expense["submitted_at"],
        "items": expense["items"],
        "rule_hits": expense["rule_hits"],
    }


def search_policy(dataset: ExpenseDataset, query: str, limit: int = 3) -> list[dict[str, Any]]:
    """检索制度条款。"""
    return dataset.search_policy(query, limit=limit)


def find_similar_expenses(dataset: ExpenseDataset, expense_id: int) -> list[dict[str, Any]]:
    """查找同提交人、同日期、同类别、同金额的其他单据明细。"""
    current = _expense_or_error(dataset, expense_id)
    if "error" in current and "id" not in current:
        return [{"error": current["error"]}]

    matches: list[dict[str, Any]] = []
    seen: set[tuple[Any, Any]] = set()
    for other in dataset.expenses:
        if other["id"] == expense_id or other["user_id"] != current["user_id"]:
            continue
        for current_item in current["items"]:
            for other_item in other["items"]:
                if (
                    current_item.get("category_code") == other_item.get("category_code")
                    and current_item.get("expense_date") == other_item.get("expense_date")
                    and _amount(current_item.get("amount")) == _amount(other_item.get("amount"))
                ):
                    key = (other["id"], other_item["id"])
                    if key not in seen:
                        seen.add(key)
                        matches.append(
                            {
                                "expense_id": other["id"],
                                "expense_no": other["expense_no"],
                                "title": other["title"],
                                "status": other["status"],
                                "item_id": other_item["id"],
                                "description": other_item["description"],
                                "amount": other_item["amount"],
                                "expense_date": other_item["expense_date"],
                            }
                        )
    matches.sort(key=lambda item: (int(item["expense_id"]), int(item["item_id"])))
    return matches


def get_approval_trail(dataset: ExpenseDataset, expense_id: int) -> list[dict[str, Any]]:
    """返回单据的审批层级、状态、审批人和意见。"""
    expense = _expense_or_error(dataset, expense_id)
    if "error" in expense and "id" not in expense:
        return [{"error": expense["error"]}]
    return [
        {
            "level": approval["level"],
            "status": approval["status"],
            "approver": approval["approver"],
            "comment": approval["comment"],
            "acted_at": approval["acted_at"],
        }
        for approval in expense["approvals"]
    ]


def check_invoice_duplicate(dataset: ExpenseDataset, expense_id: int) -> list[dict[str, Any]]:
    """检查当前单据的发票号是否在同一提交人的其他单据出现。"""
    current = _expense_or_error(dataset, expense_id)
    if "error" in current and "id" not in current:
        return [{"error": current["error"]}]

    identifiers = {
        item["invoice_no"]
        for item in current["items"]
        if item.get("invoice_no")
    }
    if not identifiers:
        return []

    matches: list[dict[str, Any]] = []
    for other in dataset.expenses:
        if other["id"] == expense_id or other["user_id"] != current["user_id"]:
            continue
        for other_item in other["items"]:
            if other_item.get("invoice_no") in identifiers:
                matches.append(
                    {
                        "expense_id": other["id"],
                        "expense_no": other["expense_no"],
                        "title": other["title"],
                        "status": other["status"],
                        "item_id": other_item["id"],
                        "description": other_item["description"],
                        "invoice_no": other_item["invoice_no"],
                    }
                )
    matches.sort(key=lambda item: (int(item["expense_id"]), int(item["item_id"])))
    return matches

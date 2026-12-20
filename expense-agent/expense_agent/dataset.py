"""本地演示单据、审批记录和制度条款的加载与检索。"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from expense_agent.errors import DataError

_CLAUSE_BLOCK_RE = re.compile(
    r"<!--\s*policy:clause\s*\n(.*?)\n-->\s*(.*?)\s*<!--\s*/policy:clause\s*-->",
    re.DOTALL,
)
_CHINESE_RE = re.compile(r"[\u4e00-\u9fff]+")
_WORD_RE = re.compile(r"[a-z0-9_]+")


@dataclass(frozen=True)
class PolicyClause:
    """一条带检索关键词的制度条款。"""

    clause_id: str
    text: str
    keywords: tuple[str, ...]
    applies_to: str


@dataclass(frozen=True)
class ExpenseDataset:
    """本地演示数据集合。"""

    expenses: tuple[dict[str, Any], ...]
    clauses: tuple[PolicyClause, ...]

    @classmethod
    def load(cls, data_dir: str | Path | None = None) -> ExpenseDataset:
        """从 data/ 目录加载单据 JSON 和制度 Markdown。"""
        root = Path(data_dir) if data_dir else default_data_dir()
        expenses_path = root / "expenses.json"
        policy_path = root / "expense_policy.md"
        try:
            raw = json.loads(expenses_path.read_text(encoding="utf-8"))
            policy_text = policy_path.read_text(encoding="utf-8")
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise DataError(f"无法加载演示数据：{exc}") from exc

        expenses = raw.get("expenses") if isinstance(raw, dict) else raw
        if not isinstance(expenses, list) or not expenses:
            raise DataError("expenses.json 中没有有效的 expenses 列表")
        ids = [expense.get("id") for expense in expenses if isinstance(expense, dict)]
        if len(ids) != len(expenses) or len(set(ids)) != len(ids):
            raise DataError("expenses.json 中的单据 id 缺失或重复")

        clauses = parse_policy(policy_text)
        if not clauses:
            raise DataError("制度文件中没有解析到任何条款")
        return cls(tuple(expenses), tuple(clauses))

    def get_expense(self, expense_id: int) -> dict[str, Any] | None:
        """按 id 查找单据。"""
        for expense in self.expenses:
            if expense.get("id") == expense_id:
                return expense
        return None

    def search_policy(self, query: str, limit: int = 3) -> list[dict[str, Any]]:
        """用关键词和字符二元组对制度条款做本地检索。"""
        if not query.strip() or limit < 1:
            return []
        lowered = query.lower()
        units = _query_units(query)
        scored: list[tuple[float, str, PolicyClause]] = []
        for clause in self.clauses:
            keyword_hits = [keyword for keyword in clause.keywords if keyword.lower() in lowered]
            text = clause.text.lower()
            unit_hits = [
                unit
                for unit in units
                if unit in text or any(unit in keyword.lower() for keyword in clause.keywords)
            ]
            score = 3.0 * len(keyword_hits) + len(unit_hits)
            if score > 0:
                scored.append((score, clause.clause_id, clause))
        scored.sort(key=lambda item: (-item[0], item[1]))
        return [
            {
                "clause_id": clause.clause_id,
                "text": clause.text,
                "score": round(score, 2),
                "keywords": list(clause.keywords),
            }
            for score, _clause_id, clause in scored[:limit]
        ]


def default_data_dir() -> Path:
    """项目默认数据目录。"""
    return Path(__file__).resolve().parents[1] / "data"


def parse_policy(text: str) -> list[PolicyClause]:
    """解析制度 Markdown 中的 policy:clause 块。"""
    clauses: list[PolicyClause] = []
    for metadata_text, body in _CLAUSE_BLOCK_RE.findall(text):
        metadata = _parse_metadata(metadata_text)
        clause_id = metadata.get("clause_id")
        if not clause_id or not body.strip():
            continue
        raw_keywords = metadata.get("keywords", "")
        keywords = tuple(
            keyword.strip()
            for keyword in re.split(r"[,，]", raw_keywords)
            if keyword.strip()
        )
        clauses.append(
            PolicyClause(
                clause_id=clause_id,
                text=body.strip(),
                keywords=keywords,
                applies_to=metadata.get("applies_to", "types=*"),
            )
        )
    return clauses


def _parse_metadata(text: str) -> dict[str, str]:
    """把 `key: value` 形式的元数据解析成字典。"""
    metadata: dict[str, str] = {}
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        metadata[key.strip()] = value.strip()
    return metadata


def _query_units(query: str) -> set[str]:
    """中文取字符二元组，英文/数字取完整词，避免依赖分词库。"""
    lowered = query.lower()
    units: set[str] = set()
    for sequence in _CHINESE_RE.findall(lowered):
        if len(sequence) == 1:
            units.add(sequence)
        else:
            units.update(sequence[index : index + 2] for index in range(len(sequence) - 1))
    units.update(
        word for word in _WORD_RE.findall(lowered) if len(word) >= 2
    )
    return units

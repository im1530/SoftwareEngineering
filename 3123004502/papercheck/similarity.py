"""基于字符 n-gram 频次向量的余弦相似度。"""
from __future__ import annotations

import math
from collections import Counter

from papercheck.errors import EmptyTextError

ORDERS = (1, 2, 3, 4)
WEIGHTS = (0.30, 0.30, 0.25, 0.15)


def count_ngrams(text: str, n: int) -> Counter[str]:
    """统计文本中相邻 n 个字符片段出现的频次。"""
    if n <= 0:
        raise ValueError("n 必须为正整数")
    if len(text) < n:
        return Counter()
    if n == 1:
        return Counter(text)
    return Counter(text[index : index + n] for index in range(len(text) - n + 1))


def cosine_similarity(first: Counter[str], second: Counter[str]) -> float:
    """计算两个频次向量的余弦相似度。"""
    if not first or not second:
        return 0.0

    if len(first) > len(second):
        first, second = second, first

    dot = sum(count * second.get(gram, 0) for gram, count in first.items())
    if dot == 0:
        return 0.0

    first_norm = math.sqrt(sum(count * count for count in first.values()))
    second_norm = math.sqrt(sum(count * count for count in second.values()))
    return dot / (first_norm * second_norm)


def _active_orders(first_length: int, second_length: int) -> list[int]:
    """只使用两边文本都存在的 n-gram 阶数。"""
    limit = min(first_length, second_length, max(ORDERS))
    return [order for order in ORDERS if order <= limit]


def similarity_details(original: str, copied: str) -> dict[int, float]:
    """返回每一阶 n-gram 的余弦分数，便于调试和性能分析。"""
    if not original or not copied:
        raise EmptyTextError("输入文本为空，无法计算重复率")

    details: dict[int, float] = {}
    for order in _active_orders(len(original), len(copied)):
        first = count_ngrams(original, order)
        second = count_ngrams(copied, order)
        details[order] = cosine_similarity(first, second)
    return details


def similarity(original: str, copied: str) -> float:
    """按 1~4 阶 n-gram 的加权余弦得到最终重复率。"""
    details = similarity_details(original, copied)
    total_weight = sum(WEIGHTS[order - 1] for order in details)
    total_score = sum(WEIGHTS[order - 1] * score for order, score in details.items())
    return total_score / total_weight

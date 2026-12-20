"""对比逐字符规范化和预编译正则规范化的耗时。"""
from __future__ import annotations

import random
import time

from papercheck.text import normalize_text
from tools.profile_similarity import VOCAB


def normalize_naive(text: str) -> str:
    """逐字符判断的朴素实现，仅用于性能对比。"""
    text = text.lower()
    return "".join(char for char in text if char.isalnum())


def main() -> None:
    """在同一份 30 万字符文本上比较两种实现。"""
    generator = random.Random(2026)
    text = "".join(generator.choice(VOCAB) for _ in range(300_000))

    start = time.perf_counter()
    naive_result = normalize_naive(text)
    naive_time = time.perf_counter() - start

    start = time.perf_counter()
    regex_result = normalize_text(text)
    regex_time = time.perf_counter() - start

    print(f"naive: {naive_time:.4f}s")
    print(f"regex: {regex_time:.4f}s")
    print(f"same result: {naive_result == regex_result}")


if __name__ == "__main__":  # pragma: no cover
    main()

"""测量题目生成和两种去重方式的耗时。"""
from __future__ import annotations

import time
from random import Random

from arithmetic_app.generator import generate_questions

COUNTS = (100, 1000, 10000)
SEED = 2026


def measure_generation() -> list[str]:
    """测量不同规模生成耗时。"""
    lines = ["generation (range=10, seed=2026)"]
    for count in COUNTS:
        start = time.perf_counter()
        questions = generate_questions(count, 10, rng=Random(SEED))
        elapsed = time.perf_counter() - start
        unique = len({question.canonical_key() for question in questions})
        lines.append(f"n={count} unique={unique} time={elapsed:.4f}s")
    return lines


def measure_dedupe() -> list[str]:
    """对比 list 线性查重和 set 常数查重。"""
    questions = generate_questions(10000, 10, rng=Random(SEED))
    keys = [question.canonical_key() for question in questions]

    start = time.perf_counter()
    seen_list: list[str] = []
    for key in keys:
        if key in seen_list:
            continue
        seen_list.append(key)
    list_elapsed = time.perf_counter() - start

    start = time.perf_counter()
    seen_set: set[str] = set()
    for key in keys:
        if key in seen_set:
            continue
        seen_set.add(key)
    set_elapsed = time.perf_counter() - start

    return [
        "dedupe 10,000 canonical keys",
        f"list linear: {list_elapsed:.4f}s unique={len(seen_list)}",
        f"set:         {set_elapsed:.4f}s unique={len(seen_set)}",
    ]


def main() -> None:
    """运行全部基准。"""
    print("\n".join(measure_generation() + [""] + measure_dedupe()))


if __name__ == "__main__":  # pragma: no cover
    main()

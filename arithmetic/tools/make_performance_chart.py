"""用 cProfile 采样生成过程，并画出最耗时函数条形图。"""
from __future__ import annotations

import cProfile
import pstats
from pathlib import Path
from random import Random

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # pylint: disable=wrong-import-position

from arithmetic_app.generator import generate_questions  # pylint: disable=wrong-import-position

DOCS_DIR = Path(__file__).resolve().parents[1] / "docs"
TOP_FUNCTIONS = 10


def _top_functions(profiler: cProfile.Profile) -> list[tuple[str, float]]:
    """从 pstats 中取出自身耗时最高的函数。"""
    stats = pstats.Stats(profiler)
    entries: list[tuple[str, float]] = []
    for key, value in stats.stats.items():
        filename, lineno, function = key
        self_time = value[2]
        entries.append((f"{Path(filename).name}:{lineno}:{function}", self_time))
    entries.sort(key=lambda item: item[1], reverse=True)
    return entries[:TOP_FUNCTIONS]


def build_profile() -> list[tuple[str, float]]:
    """对生成 10,000 道题的过程做 cProfile。"""
    profiler = cProfile.Profile()
    profiler.enable()
    generate_questions(10000, 10, rng=Random(2026))
    profiler.disable()
    return _top_functions(profiler)


def draw_chart(entries: list[tuple[str, float]]) -> None:
    """画出自身耗时条形图。"""
    labels = [label for label, _ in reversed(entries)]
    values = [value for _, value in reversed(entries)]
    figure, axis = plt.subplots(figsize=(12, 7))
    axis.barh(labels, values, color="#4C72B0")
    axis.set_xlabel("self time (seconds)")
    axis.set_title("cProfile: generate 10,000 questions (range=10)")
    axis.tick_params(axis="y", labelsize=8)
    figure.tight_layout()
    figure.savefig(DOCS_DIR / "performance_profile.png", dpi=150, bbox_inches="tight")
    plt.close(figure)


def write_report(entries: list[tuple[str, float]]) -> None:
    """写出函数耗时文本报告。"""
    lines = ["cProfile top functions by self time", "questions: 10,000", ""]
    lines.extend(f"{label}: {value:.6f}s" for label, value in entries)
    (DOCS_DIR / "performance_profile.txt").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main() -> None:
    """生成性能报告和图表。"""
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    entries = build_profile()
    draw_chart(entries)
    write_report(entries)
    print(f"wrote {DOCS_DIR / 'performance_profile.png'}")


if __name__ == "__main__":  # pragma: no cover
    main()

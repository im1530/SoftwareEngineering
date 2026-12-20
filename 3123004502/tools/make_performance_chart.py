"""把 cProfile 的自耗时结果画成柱状图，输出到 docs/ 目录。"""
from __future__ import annotations

import pstats
from pathlib import Path

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from tools.profile_similarity import build_texts, run_profile

ROOT = Path(__file__).resolve().parents[1]


def _top_functions(stats: pstats.Stats, limit: int = 10) -> list[tuple[str, float]]:
    """从 pstats 结果中取自身耗时最高的函数。"""
    entries = []
    for key, value in stats.stats.items():
        filename, lineno, function = key
        self_time = value[2]
        entries.append((f"{Path(filename).name}:{lineno}:{function}", self_time))
    entries.sort(key=lambda item: item[1], reverse=True)
    return entries[:limit]


def main() -> None:
    """运行性能分析并生成 docs/performance_profile.png 和文本报告。"""
    original, copied = build_texts()
    profiler, score = run_profile(original, copied)
    stats = pstats.Stats(profiler)
    top = _top_functions(stats)

    docs = ROOT / "docs"
    docs.mkdir(exist_ok=True)
    report_lines = [
        "cProfile top functions by self time",
        f"text lengths: {len(original)} / {len(copied)}",
        f"score: {score:.4f}",
        "",
    ]
    report_lines.extend(f"{name}: {seconds:.6f}s" for name, seconds in top)
    (docs / "performance_profile.txt").write_text(
        "\n".join(report_lines) + "\n", encoding="utf-8"
    )

    names = [name for name, _seconds in top][::-1]
    seconds = [value for _name, value in top][::-1]
    figure = Figure(figsize=(11, 6))
    canvas = FigureCanvasAgg(figure)
    axis = figure.add_subplot(111)
    axis.barh(names, seconds, color="#4C78A8")
    axis.set_xlabel("self time (seconds)")
    axis.set_title("cProfile: top functions by self time")
    figure.tight_layout()
    canvas.draw()
    figure.savefig(docs / "performance_profile.png", dpi=150)
    print("wrote", docs / "performance_profile.png")


if __name__ == "__main__":  # pragma: no cover
    main()

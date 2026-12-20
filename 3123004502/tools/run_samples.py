"""在官方样例上批量运行查重并打印各阶相似度。"""
from __future__ import annotations

import argparse
from pathlib import Path

from papercheck.reader import read_text
from papercheck.similarity import similarity, similarity_details
from papercheck.text import normalize_text

ROOT = Path(__file__).resolve().parents[1]

SAMPLE_NAMES = (
    "orig_0.8_add.txt",
    "orig_0.8_del.txt",
    "orig_0.8_dis_1.txt",
    "orig_0.8_dis_10.txt",
    "orig_0.8_dis_15.txt",
)


def main() -> None:
    """解析样例目录并逐个计算相似度。"""
    parser = argparse.ArgumentParser(description="在官方样例上运行论文查重")
    parser.add_argument("sample_dir", nargs="?", default=str(ROOT / "sample"))
    args = parser.parse_args()
    sample_dir = Path(args.sample_dir)

    original = normalize_text(read_text(str(sample_dir / "orig.txt")))
    print(f"orig: {len(original)} chars")
    for name in SAMPLE_NAMES:
        copied = normalize_text(read_text(str(sample_dir / name)))
        score = similarity(original, copied)
        details = similarity_details(original, copied)
        detail_text = " ".join(
            f"{order}gram={value:.4f}" for order, value in details.items()
        )
        print(f"{name}: {score:.4f}  ({detail_text})")


if __name__ == "__main__":  # pragma: no cover
    main()

"""使用 cProfile 分析相似度计算的热点函数。"""
from __future__ import annotations

import cProfile
import pstats
import random

from papercheck.similarity import similarity

VOCAB = (
    "的一是了我不人在他有这个上们来到时大地为子中你说生国年着就那和要她出也得里后自以会家可下而过天去"
    "能对小多然于心学么之都好看起发当没成只如事把还用第样道想作种开美总从无情己面最女但现前些所同日"
    "手又行意动方期它头经长儿回位分爱老因很给名法间斯知世什两次使身者被高已亲其进此话常与活正感"
)


def build_texts(length: int = 300_000, seed: int = 2026) -> tuple[str, str]:
    """生成一对可复现的大文本：原文和删除约 20% 字符后的版本。"""
    generator = random.Random(seed)
    original = "".join(generator.choice(VOCAB) for _ in range(length))
    copied = "".join(char for char in original if generator.random() > 0.2)
    return original, copied


def run_profile(original: str, copied: str) -> tuple[cProfile.Profile, float]:
    """运行一次相似度计算并返回 cProfile 结果。"""
    profiler = cProfile.Profile()
    profiler.enable()
    score = similarity(original, copied)
    profiler.disable()
    return profiler, score


def main() -> None:
    """打印按自身耗时排序的前 15 个函数。"""
    original, copied = build_texts()
    profiler, score = run_profile(original, copied)
    print(f"text lengths: {len(original)} / {len(copied)}")
    print(f"score: {score:.4f}")
    stats = pstats.Stats(profiler).strip_dirs().sort_stats("tottime")
    stats.print_stats(15)


if __name__ == "__main__":  # pragma: no cover
    main()

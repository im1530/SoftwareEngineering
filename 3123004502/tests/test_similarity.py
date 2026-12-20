"""相似度、规范化和答案格式的基础单元测试。"""
from __future__ import annotations

import math
import unittest

from papercheck.errors import EmptyTextError
from papercheck.similarity import (
    count_ngrams,
    cosine_similarity,
    similarity,
)
from papercheck.text import normalize_text
from papercheck.writer import format_score


class SimilarityTests(unittest.TestCase):
    """核心算法和格式化函数的基础测试。"""

    def test_identical_text_scores_one(self) -> None:
        """完全相同的文本相似度应为 1。"""
        text = "今天天气很好，我们一起去图书馆学习。"
        self.assertAlmostEqual(similarity(text, text), 1.0, places=12)

    def test_unrelated_text_stays_low(self) -> None:
        """不相关文本的相似度应较低。"""
        first = "红树林生长在热带和亚热带的海岸潮间带上。"
        second = "代码复用是软件工程中被反复讨论的议题。"
        self.assertLess(similarity(first, second), 0.15)

    def test_hand_computed_bigram_cosine(self) -> None:
        """二元组频次向量的余弦可以手算验证。"""
        first = count_ngrams("甲乙甲乙", 2)
        second = count_ngrams("甲乙乙甲", 2)
        expected = 3 / math.sqrt(15)
        self.assertAlmostEqual(cosine_similarity(first, second), expected, places=12)

    def test_ngram_counts_keep_multiplicity(self) -> None:
        """频次必须保留，不改写成集合。"""
        self.assertEqual(count_ngrams("aaaa", 2), {"aa": 3})

    def test_normalize_removes_punctuation_and_case(self) -> None:
        """规范化去掉标点空白、转小写并统一全半角。"""
        self.assertEqual(normalize_text("Hello,  World! ＡＢＣ１２３。"), "helloworldabc123")

    def test_empty_text_raises(self) -> None:
        """空文本无法计算相似度。"""
        with self.assertRaises(EmptyTextError):
            similarity("", "内容")

    def test_format_score_rounds_to_two_decimals(self) -> None:
        """答案格式固定为两位小数。"""
        self.assertEqual(format_score(2 / 3), "0.67")
        self.assertEqual(format_score(0.8), "0.80")


if __name__ == "__main__":
    unittest.main()
